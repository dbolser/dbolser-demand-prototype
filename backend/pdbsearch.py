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


def patent_database_record(patent_number):

    conn = None

    try:

        logger.info("Patent DB : Connect")

        # Connect to your PostgreSQL database
        conn = psycopg2.connect(
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
                host=os.getenv("DB_HOST"),
                port=os.getenv("DB_PORT"),
                database=os.getenv("DB_NAME"),
                sslmode='require'
            )
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        logger.info("Patent DB : Rertieve")

        # SQL query using %s as the placeholder
        sql_query = """SELECT
                            _id,
                            metadata_publication_title,
                            metadata_abstract,
                            metadata_keywords
                        FROM 
                            patents 
                        WHERE 
                            metadata_publication_number = %s;"""

        # Execute the query (parameters must be in a tuple or list)
        cursor.execute(sql_query, (patent_number,))

        # Fetch the result
        record = cursor.fetchone()

        return dict(record) if record else None

    except (Exception, Error) as error:
        logger.error(f"Error while connecting to PostgreSQL: {error}")
    finally:
        if conn:
            cursor.close()
            conn.close()

def test_patent_number_search():

    result = patent_database_record('US11861747')

    print(result)

    return


if __name__ == "__main__":

    test_patent_number_search()

