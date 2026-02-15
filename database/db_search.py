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

# Note : 165519 for index 2 Request entitiy too large


def hybrid_search(container, query_text, query_embedding, top_k=5):
    """
    Performs a hybrid search combining Vector Search and Full-Text Search 
    using Reciprocal Rank Fusion (RRF).
    """
    
    # The query uses RRF to combine the scores of vector distance and text relevance
    search_query = f"""
    SELECT TOP {top_k} c.title, c.abstract
    FROM c
    ORDER BY RANK RRF(
        FullTextScore(c.title, c.abstract),
        VectorDistance(c.embedding, {query_embedding})
    )
    """

    try:
        results = container.query_items(
            query=search_query,
            enable_cross_partition_query=True
        )
        
        return list(results)

    except Exception as e:
        print(f"An error occurred during hybrid search: {e}")
        return []
    
def search_cancer_drug(container):
    """
    Executes a fuzzy full-text search for 'red' and 'bycycle' (typo-tolerant).
    """
    
    # Defining the query exactly as requested
    query = """
    SELECT TOP 10 c.title
    FROM c
    WHERE FullTextContains(c.title, {"term": "cancer", "distance": 1}) 
      AND FullTextContains(c.title, {"term": "drug", "distance": 2})
    """

    # Executing the query
    # enable_cross_partition_query is usually required for global searches
    items = container.query_items(
        query=query,
        enable_cross_partition_query=True
    )

    # Convert the resulting proxy object to a list
    results = list(items)
    
    return results

def get_top_ranked_medical_results(container):
    """
    Executes a ranked full-text search for 'drug' and 'cancer' in the title.
    """
    
    # The query uses the RANK keyword to sort by the relevance score
    # produced by the FullTextScore function.
    query = """
    SELECT TOP 10 c.id,c.title,c.abstract
    FROM c
    ORDER BY RANK FullTextScore(c.abstract, "drug", "cancer")
    """

    # execute_query returns a proxy object that we convert to a list
    items = container.query_items(
        query=query,
        enable_cross_partition_query=True
    )

    results = list(items)
    
    return results

def search_with_scores(container, term1="drug", term2="cancer"):
    """
    Executes a ranked full-text search and returns the relevance score for each item.
    """
    
    # We include FullTextScore in the SELECT statement to see the value
    query = """
    SELECT TOP 10 
        c.id, 
        c.title
    FROM c
    ORDER BY RANK FullTextScore(c.title, @t1, @t2)
    """

    parameters = [
        {"name": "@t1", "value": term1},
        {"name": "@t2", "value": term2}
    ]

    items = container.query_items(
        query=query,
        parameters=parameters,
        enable_cross_partition_query=True
    )

    return list(items)


def vector_search(container, query_embedding, top_k=5):
    """
    Performs a pure vector search (ANN) using the DiskANN index.
    """
    
    # query_embedding should be a list of 1536 floats
    search_query = {
        "query": f"""
            SELECT TOP {top_k} c.title, c.abstract, 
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


    """"


    query_vector = embedding(query_text,aiclient)
    search_results = vector_search(container, query_vector, top_k=5)
    for sr in search_results:
        print(sr['SimilarityScore'],sr['title'])
    print()

    """

    search_results = search_with_scores(container)

    for sr in search_results:
        print(sr['id'])
        print(sr['title'])
        print()



if __name__ == "__main__":


    main()



