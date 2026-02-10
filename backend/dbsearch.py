import psycopg2
from psycopg2 import Error
from typing import List
import os
from dotenv import load_dotenv
load_dotenv()
import logging
from psycopg2.extras import RealDictCursor
import json
import glob

from epsearch import api_search

from collections import defaultdict

logger = logging.getLogger("uvicorn")

from ai import aws_bedrock as gen_embedding

file_paths = glob.glob("./backend/datasources/*.json")
DATATABLES = [json.load(open(f, 'r')) for f in file_paths]

DB_TABLE = "demand_v0_beta_open_grants"

def search_demand_database(text,tables=[DB_TABLE]):

    id_to_name = {item["id"]: item["name"] for item in DATATABLES}
    id_to_map = {item["id"]: item["map"] for item in DATATABLES}
    id_to_type = {item["id"]: item["type"] for item in DATATABLES}
    id_to_index = [item["id"] for item in DATATABLES]

    e = gen_embedding(text)

    formatted_results = []

    epsearch_id = 0
    
    for table in tables:

        type = id_to_type.get(table)

        if type == "postgressql":

            results = perform_search(e,table=table,mapping=id_to_map.get(table))
            for r in results:

                r['score'] = 1 - r['distance'] / 2
                r['closingDate'] = str(r['closingdate']) if r['closingdate'] is not None else None
                r['table'] = table
                r['tablename'] = id_to_name.get(table)
                del r['distance']
                formatted_results.append(r)

        elif type == "api":

            index = id_to_index.index(table)

            function = DATATABLES[index]['function']

            results = api_search(text,function)

            for r in results:

                r['id'] = epsearch_id
                r['score'] = 1.0
                r['table'] = table
                r['tablename'] = id_to_name.get(table)
                formatted_results.append(r)

                epsearch_id = epsearch_id + 1

        else:
            pass



    return formatted_results

def demand_database_record(record_id,table=DB_TABLE):

    id_to_map = {item["id"]: item["map_details"] for item in DATATABLES}

    mapping=id_to_map.get(table)

    if mapping is None:
        mapping = {
            "id": "id",
            "title": "title",
            "stage": "stage",
            "funder": "funder",
            "closingdate": "closingdate",
            "value": "value",
            "description": "description",
            "contact": "contact",
            "email": "email",
            "phone": "phone",
            "link": "link"
        }

    select_clauses = [f'{v} AS "{k}"' for k, v in mapping.items() if all((k, v))]
    select_statement = ", ".join(select_clauses)

    conn = None

    try:

        logger.info("Demand DB : Connect")

        # Connect to your PostgreSQL database
        conn = psycopg2.connect(
                user=os.getenv("DEV_DB_USER"),
                password=os.getenv("DEV_DB_PSWD"),
                host=os.getenv("DEV_DB_HOST"),
                port=os.getenv("DEV_DB_PORT"),
                database=os.getenv("DEV_DB_NAME"),
                sslmode='require'
            )
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        logger.info("Demand DB : Retrieve Record")

        # SQL query using %s as the placeholder
        sql_query = f"""SELECT
                        {select_statement}
                        FROM 
                            {table} 
                        WHERE 
                        id = %s;"""

        # Execute the query (parameters must be in a tuple or list)
        cursor.execute(sql_query, (record_id,))

        # Fetch the result
        record = cursor.fetchone()

        return dict(record) if record else None

    except (Exception, Error) as error:
        logger.error(f"Error while connecting to PostgreSQL: {error}")
    finally:
        if conn:
            cursor.close()
            conn.close()


def perform_search(query_vector: List[float], k: int = 5,table=DB_TABLE,mapping=None):
    """Performs a vector similarity search."""

    if mapping is None:
        mapping = {
            "id": "id",
            "title": "title",
            "stage": "stage",
            "funder": "funder",
            "closingdate": "closingdate",
            "value": "value"
        }
    
    select_clauses = [f'{v} AS "{k}"' for k, v in mapping.items()]
    select_clauses.append("embedding <=> %s::vector AS distance")
    
    select_statement = ", ".join(select_clauses)
    
    # Cosine distance operator is '<=>' in pgvector. 
    # The ORDER BY clause ensures we get the nearest neighbors first.
    sql_query = f"""
    SELECT 
        {select_statement}
    FROM 
        {table}
    ORDER BY 
        distance ASC
    LIMIT 
        %s;
    """
    
    connection = None
    cursor = None

    try:


        logger.info("Demand DB : Connect")
        
        # 2. Establish a connection with SSL requirement
        conn = psycopg2.connect(
            user=os.getenv("DEV_DB_USER"),
            password=os.getenv("DEV_DB_PSWD"),
            host=os.getenv("DEV_DB_HOST"),
            port=os.getenv("DEV_DB_PORT"),
            database=os.getenv("DEV_DB_NAME"),
            sslmode='require'
        )

        logger.info("Demand DB : Search Starterd")

        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            # Pass the query vector and k (limit) as parameters
            cur.execute(sql_query, (query_vector, k))
            results = cur.fetchall()

            logger.info("Demand DB : Search Complete")
            return [dict(row) for row in results]
        
        
    except (Exception, Error) as error:
        logger.error(f"Error while connecting to PostgreSQL or executing query: {error}")

        return None
    

# Test and development functions

def test_search():

    TEST_TEXT = """
  Please note this solicitation is not ready to be issued as of this date. The Embassy of the United States in Tokyo, Japan, will launch the solicitation on the SAM.gov website when it is available. The Government may award the Purchase Order based on the initial quotation without discussion. The resultant contract/Purchase Order will be firm fixed price.? The Government is planning a pre-quotation conference and the date for this conference will be in the solicitation. All contractors shall be registered in the SAM (System for Award Management) Database https://www.sam.gov prior to submitting a quotation pursuant to FAR provision 52.204-7. Therefore, prospective quoters are required to register prior to the submittal of quotations. Electronic Submission/Responses: This opportunity allows for electronic responses. Please submit your quote prior to the response date and time. Please ensure your email with your quote does not exceed 15MB, if it does then you might have to send more than one email."""
    
    TEST_TEXT = 'cancer drug trials'

    results = search_demand_database(TEST_TEXT,tables=['api_news_api'])

    return

def test_record():

    record = demand_database_record(1,table='demand_v0_beta_dev')

    print(record)


if __name__ == "__main__":


    test_search()