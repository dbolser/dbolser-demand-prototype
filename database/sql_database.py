import os
import sys
import argparse
import logging
import psycopg2
from psycopg2 import extras

import pandas as pd
from sqlalchemy import create_engine
from typing import List, Dict
from pathlib import Path

from ai import aws_bedrock as gen_embedding
from ai import aws_bedrock_multiple as gen_embeddings

from dotenv import load_dotenv

logging.basicConfig(
    level=logging.INFO,
    filename='database.log',
    filemode='w',  
    format='%(asctime)s - %(levelname)s - %(message)s'
)

#Create some embeddings

EMBEDDING_MODEL = 'amazon.titan-embed-text-v1'

# Load PostgreSQL database details

load_dotenv()

DB_NAME = os.getenv("DEV_DB_NAME")
DB_USER = os.getenv("DEV_DB_USER")
DB_PSWD = os.getenv("DEV_DB_PSWD")
DB_HOST = os.getenv("DEV_DB_HOST")
DB_PORT = os.getenv("DEV_DB_PORT")

# Test connections

def test_connection():

    connection = psycopg2.connect(
        user=DB_USER,
        password=DB_PSWD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        sslmode='require'
    )

    # 3. Create a cursor
    cursor = connection.cursor()
    cursor.execute('SELECT version()')
    db_version = cursor.fetchall()
    print(db_version)
    cursor.close()

    return

#SBIR_AWARDS_DATA

SQL_TABLE_SBRI_AWARD = "public_sbri_awards_test"

SQL_QUERY_CREATE_TABLE_SBRI_AWARD = """
CREATE TABLE public_sbri_awards_test (
    id SERIAL PRIMARY KEY,
    award_title TEXT,
    company_name TEXT,
    award_amount NUMERIC(10, 2),
    award_year INTEGER,
    abstract TEXT,
    abstract_summary TEXT,
    company_url TEXT,
    proposal_award_date DATE,
    contract_end_data DATE,
    phase TEXT,
    agency TEXT,
    address TEXT,
    pi_name TEXT, 
    pi_email TEXT,
    poc_name TEXT,
    poc_email TEXT,
    embedding VECTOR(1536)
);
"""

DATA_FOLDER_SBIR_AWARD = './data/SBIR_AWARDS/'
CSV_TEST_FILE_PATH = "./data/TESTS/sbir_awards.csv"
CSV_TEST_FILE_PATH = "./data/SBIR_AWARDS/00.csv"

CSV_SBIR_AWARDS = "./data/SBIR_AWARDS/award_data.csv"

SQL_COLUMN_MAPPING: Dict[str, str] = {
    'Award Title': 'award_title',
    'Company Name': 'company_name',
    'Award Amount': 'award_amount',
    'Award Year': 'award_year',
    'Abstract' : 'abstract',
    'Company URL':'company_url',
    'Proposal Award Date': 'proposal_award_date',
    'Contract End Date' : 'contract_end_data',
    'Phase':'phase',
    'PI Name':'pi_name',
    'PI Email':'pi_email',
    'POC Name':'poc_name',
    'POC Email':'poc_email'
}

# Heloper functions for load CSV data into DB

def load_csv_to_sql_with_pandas(tablename: str, 
                                csv_filepath: str, 
                                sql_column_map: Dict[str, str]):
    """
    Uses Pandas to read specified columns from a CSV and write them 
    directly to a PostgreSQL table via SQLAlchemy.
    """

    records_added = None

    # 1. Construct the SQLAlchemy Connection String
    # Format: postgresql://user:password@host:port/dbname
    try:
        engine_url = (
            f"postgresql://{DB_USER}:{DB_PSWD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        )
        engine = create_engine(engine_url)
        logging.debug(f"SQLAlchemy engine created for {DB_NAME}.")
        
    except Exception as e:
        logging.error(f"Error creating database engine: {e}")
        return

    # 2. Read CSV and Select Columns using 'usecols'
    try:
        # The usecols parameter is the most efficient way to filter columns 
        # as pandas only loads these columns into memory.

        column_names: List[str] = list(sql_column_map.keys()) 

        df = pd.read_csv(
            csv_filepath, 
            usecols=column_names
        )
        df = df.rename(columns=sql_column_map)

        logging.debug(f"CSV file loaded successfully. DataFrame shape: {df.shape}")
        
    except FileNotFoundError:
        logging.error(f"Error: CSV file not found at {csv_filepath}")
        return
    except ValueError as e:
        logging.error(f"Error loading CSV (check column names): {e}")
        return
    except Exception as e:
        logging.error(f"An unexpected error occurred during CSV read: {e}")
        return

    # 3. Write DataFrame to SQL Database
    try:
        # df.to_sql is the simplest and most robust way to write data.
        df.to_sql(
            name=tablename, 
            con=engine, 
            if_exists='append',  # Options: 'fail', 'replace', 'append'
            index=False          # Do not write the DataFrame index as a column
        )
        logging.debug(f"Successfully transferred {len(df)} rows to '{tablename}'.")

        records_added = len(df)

    except Exception as e:
        logging.error(f"Error writing to SQL table: {e}")

    return records_added

def load_csv_multiple(tablename: str, 
                      folderpath: str, 
                      sql_column_map: Dict[str, str]):
    
    total_records_add = 0
    folder = Path(folderpath)
    file_paths = [item for item in folder.iterdir() if item.is_file()]

    for csv_file in file_paths:
        try:

            logging.info(f"CSV: '{csv_file}' to SQL_TABLE: '{tablename}'")
            records_added = load_csv_to_sql_with_pandas(tablename,csv_file,sql_column_map)
            total_records_add = total_records_add + records_added
            logging.info(f"CSV: '{csv_file}' to SQL_TABLE: '{tablename}' added {records_added}")
        except:
            logging.error("Error: ", csv_file)
    
    logging.info(f"TOTAL_ADDED '{tablename}' added {total_records_add}")

    return

# CLass to manage databaes

class DatabaseManager:

    """
    A class to manage connection, table creation, and data insertion
    for a PostgreSQL database using psycopg2.
    """

    def __init__(self):
        """Initializes database parameters."""
        self.dbname = DB_NAME
        self.user = DB_USER
        self.password = DB_PSWD
        self.host = DB_HOST
        self.port = DB_PORT
        self.conn = None
        self.cursor = None

    def connect(self) -> bool:
        """Establishes a connection to the PostgreSQL database."""
        try:
            logging.info(f"Connecting to database '{self.dbname}'...")
            self.conn = psycopg2.connect(
                dbname=self.dbname,
                user=self.user,
                password=self.password,
                host=self.host,
                port=self.port,
                sslmode='require'
            )
            # Set up the cursor
            self.cursor = self.conn.cursor()
            logging.info("Connection successful.")
            return True
        except psycopg2.Error as e:
            logging.error(f"Connection failed: {e}")
            self.conn = None
            self.cursor = None
            return False

    def close(self):
        """Closes the cursor and the database connection."""
        if self.cursor:
            self.cursor.close()
            logging.info("Cursor closed.")
        if self.conn:
            self.conn.close()
            logging.info("Connection closed.")

        return 

    def create_table(self, table_name: str, create_table_query: str):
        """
        Creates a new table with a predefined schema.
        Drops the table if it already exists for a clean run.
        """

        if not self.conn:
            logging.error("No active connection. Cannot create table.")
            return

        logging.info(f"Attempting to create table '{table_name}'...")
        try:
            self.cursor.execute(create_table_query)
            self.conn.commit()
            logging.info(f"Table '{table_name}' created successfully.")
        except psycopg2.Error as e:
            self.conn.rollback()
            logging.error(f"Error creating table: {e}")

        return 

    def delete_table(self,table_name: str):
        """
        Deletes table.
        """

        if not self.conn:
            logging.error("No active connection. Cannot create table.")
            return
        
        try:
            self.cursor.execute(f"DROP TABLE IF EXISTS {table_name} CASCADE;")
            self.conn.commit()
            logging.info(f"Table '{table_name}' deleted.")
        except psycopg2.Error as e:
            self.conn.rollback()
            logging.error(f"Error creating table: {e}")

        return
    
    def embeddings_null_count(self,table_name: str,
                            text_columnn:str,
                            embedding_column: str):
        
        if not self.conn:
            logging.error("No active connection. Cannot create table.")
            return None
    
        try:

            select_query = f"""
                            SELECT COUNT(*)
                            FROM {table_name}
                            WHERE embedding IS NULL;
                            """
                        
            self.cursor.execute(select_query)
            response = self.cursor.fetchall()
            count_int = int(response[0][0])

            logging.info(f"Embedding Count: {count_int}")
          
            return count_int
                    
        except psycopg2.Error as e:
            self.conn.rollback()
            logging.error(f"Error generating embeddings: {e}")
            return None
        
    def generate_embeddings(self,table_name: str,
                            text_columnn:str,
                            embedding_column: str,
                            limit: int = 20):
        
        if not self.conn:
            logging.error("No active connection. Cannot create table.")
            return
         
        try:

            logging.info(f"Generating embeddings getting text: {table_name} : {embedding_column}")

            select_query = f"""
                    SELECT id, {text_columnn} 
                    FROM {table_name} 
                    WHERE {embedding_column} IS NULL 
                    LIMIT {str(limit)};
                    """
                        
            self.cursor.execute(select_query)
            records_to_process = self.cursor.fetchall()

                    
        except psycopg2.Error as e:
            self.conn.rollback()
            logging.error(f"Error generating embeddings: {e}")


        try:

            try:

                logging.info(f"Generating embeddings bacth: {table_name} : {embedding_column}")

                ids, texts = [list(t) for t in zip(*records_to_process)]
                new_texts = [' ' if x is None or x == '' else x for x in texts]
                res = gen_embeddings(new_texts,ids)
    
            except Exception as e:

                logging.error(f"Error geting embedding: {table_name} : {embedding_column}")

            try:

                logging.info(f"Uplodading embeddings: {table_name} : {embedding_column}")

                update_query = f"""
                UPDATE {table_name}
                SET {embedding_column} = %s
                WHERE id = %s;
                """

                update_data = []
                for r in res:
                    update_data.append((r['e'],r['id']))
                
                with self.conn.cursor() as cur:
                    extras.execute_batch(
                        cur,
                        update_query,
                        update_data
                    )
                    self.conn.commit()

            except psycopg2.Error as e:
                self.conn.rollback()
                logging.error(f"Error uploadingembeddings : {table_name} : {embedding_column} : error: {e}")

                
        except:

            logging.error(f"Embeeding Error: {table_name},{text_columnn}")



# Build and maintain databses

def create_tables():

    db_manager = DatabaseManager()

    try:
        if not db_manager.connect():
            return

        db_manager.create_table(SQL_TABLE_SBRI_AWARD,SQL_QUERY_CREATE_TABLE_SBRI_AWARD)

    finally:
        db_manager.close()

def delete_tables():

    db_manager = DatabaseManager()

    try:
        if not db_manager.connect():
            return

        db_manager.delete_table(SQL_TABLE_SBRI_AWARD)

    finally:
        
        db_manager.close()

def generate_embeddings(N=1):

    db_manager = DatabaseManager()

    try:
        if not db_manager.connect():
            return
        
        for i in range(0,N):

            c = db_manager.embeddings_null_count(SQL_TABLE_SBRI_AWARD,
                                        'abstract',
                                        'embedding')
            

            if c > 0:
                db_manager.generate_embeddings(SQL_TABLE_SBRI_AWARD,
                                            'abstract',
                                            'embedding')
                
            else:
                break

    finally:
        
        db_manager.close()



if __name__ == "__main__":

    #load_csv_to_sql_with_pandas(SQL_TABLE_SBRI_AWARD,
    #                            CSV_TEST_FILE_PATH,
    #                            SQL_COLUMN_MAPPING)

    #load_csv_to_sql_with_pandas(SQL_TABLE_SBRI_AWARD,CSV_SBIR_AWARDS,SQL_COLUMN_MAPPING)

    #load_csv_multiple(SQL_TABLE_SBRI_AWARD,
    #                  DATA_FOLDER_SBIR_AWARD,
    #                  SQL_COLUMN_MAPPING)


    #create_tables()

    #delete_tables()

    #create_tables()

    generate_embeddings()



