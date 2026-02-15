import os
from azure.cosmos import CosmosClient
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()

DB_URL = os.environ.get("AZURE_COSMOS_ENDPOINT")
DB_KEY = os.environ.get("AZURE_COSMOS_KEY")
DB_NAME = os.environ.get("AZURE_COMOS_DATABASE_NAME")
DB_CONTAINER_NAME = "grants"

EMBEDDING_MODEL = os.environ['EMBEDDING_MODEL']

def vector_search(container, query_embedding, top_k=5):
    """
    Performs a pure vector search (ANN) using the DiskANN index.
    """
    

    search_query = {
        "query": f"""
            SELECT TOP {top_k} c.title, c.abstract, c.source_name, 
            VectorDistance(c.embedding, @embedding) AS SimilarityScore
            FROM c
            ORDER BY VectorDistance(c.embedding, @embedding)
        """,
        "parameters": [
            {"name": "@embedding", "value": query_embedding}
        ]
    }

    try:
        results = container.query_items(
            query=search_query["query"],
            parameters=search_query["parameters"],
            enable_cross_partition_query=True
        )
        
        return list(results)

    except Exception as e:
        print(f"Vector search failed: {e}")
        return []

def embedding(text_to_embed,client):

    # 3. Create the embedding
    response = client.embeddings.create(
        input=text_to_embed,
        model=EMBEDDING_MODEL
    )

    return response.data[0].embedding


def main():

    client = CosmosClient(DB_URL, credential=DB_KEY)
    database = client.get_database_client(DB_NAME)
    container = database.get_container_client(DB_CONTAINER_NAME)


    aiclient = AzureOpenAI(
                    api_version=os.environ['API_VERSION'],
                    azure_endpoint=os.environ['MODEL_ENDPOINT'],
                    api_key=os.environ['KEY'],
                    )


    query_text = "a method to detect breast cancer"

    query_vector = embedding(query_text,aiclient)


    search_results = vector_search(container, query_vector, top_k=100)
    for sr in search_results:
        print(sr['SimilarityScore'],sr['source_name'],sr['title'])



if __name__ == "__main__":


    main()



