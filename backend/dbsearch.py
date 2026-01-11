import psycopg2
from psycopg2 import Error
from typing import List
import os
from dotenv import load_dotenv
load_dotenv()
import logging
from psycopg2.extras import RealDictCursor

from collections import defaultdict

logger = logging.getLogger("uvicorn")

from ai import aws_bedrock as gen_embedding


DATATABLES = [
    {"id": "demand_v0_beta_open_grants", "name": "USA - Open Grants", "code":"Grants","enabled": True},
    {"id": "demand_v0_beta", "name": "USA - Grants ; Contracts ; SBIR", "code":"All","enabled": True},
    {"id": "public_sbri_awards", "name": "USA - SBIR", "code":"SBIR", "enabled": False}
]


DB_TABLE = "demand_v0_beta_open_grants"

def search_demand_database(text,tables=[DB_TABLE]):

    id_to_code = {item["id"]: item["code"] for item in DATATABLES}

    e = gen_embedding(text)

    formatted_results = []
    
    for table in tables:


        print(id_to_code)

        results = perform_search(e,table=table)
        for r in results:

            formatted_results.append({
                "id":r[0],
                "title":r[1],
                "score":1 - r[6] / 2,
                "stage":r[2],
                "funder":r[3],
                "closingDate":str(r[4]),
                "value":r[5],
                "table":table,
                'tablecode':id_to_code.get(table)
            })

    return formatted_results

def demand_database_record(record_id,table=DB_TABLE):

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
                        id,
                        uuid,
                        title,
                        stage, 
                        funder,
                        closingdate,
                        value,
                        description,
                        contact,
                        email,
                        phone,
                        link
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


def perform_search(query_vector: List[float], k: int = 5,table=DB_TABLE):
    """Performs a vector similarity search."""
    
    # Cosine distance operator is '<=>' in pgvector. 
    # The ORDER BY clause ensures we get the nearest neighbors first.
    sql_query = f"""
    SELECT 
        id,
        title,
        stage, 
        funder,
        closingdate,
        value,
        embedding <=> %s::vector AS distance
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

        with conn.cursor() as cur:
            # Pass the query vector and k (limit) as parameters
            cur.execute(sql_query, (query_vector, k))
            results = cur.fetchall()

            logger.info("Demand DB : Search Complete")
            return results
        
        
    except (Exception, Error) as error:
        logger.error(f"Error while connecting to PostgreSQL or executing query: {error}")

        return None
    

# Test and development functions

def test_search():

    TEST_TEXT = """
  Please note this solicitation is not ready to be issued as of this date. The Embassy of the United States in Tokyo, Japan, will launch the solicitation on the SAM.gov website when it is available. The Government may award the Purchase Order based on the initial quotation without discussion. The resultant contract/Purchase Order will be firm fixed price.? The Government is planning a pre-quotation conference and the date for this conference will be in the solicitation. All contractors shall be registered in the SAM (System for Award Management) Database https://www.sam.gov prior to submitting a quotation pursuant to FAR provision 52.204-7. Therefore, prospective quoters are required to register prior to the submittal of quotations. Electronic Submission/Responses: This opportunity allows for electronic responses. Please submit your quote prior to the response date and time. Please ensure your email with your quote does not exceed 15MB, if it does then you might have to send more than one email."""


    results = search_demand_database(TEST_TEXT)

    for r in results:

        print(r['score'],' : ',r["id"],' : ',r['closingDate'],' : ', r['title'])

    return

def test_record():

    record = demand_database_record(1)

    print(record)


if __name__ == "__main__":


    test_search()