import os
import concurrent.futures
from azure.cosmos import CosmosClient
from openai import AzureOpenAI
from dotenv import load_dotenv
import tiktoken

from mock_db_data import RECORD_01,RECORD_02,RECORD_03

import re

load_dotenv()

DB_URL = os.environ.get("AZURE_COSMOS_ENDPOINT")
DB_KEY = os.environ.get("AZURE_COSMOS_KEY")
DB_NAME = os.environ.get("AZURE_COMOS_DATABASE_NAME")
DB_CONTAINER_NAME = "grants"

EMBEDDING_MODEL = os.environ['EMBEDDING_MODEL']
EMBEDDING_MAX_TOKENS = 8192

def vector_search(container, query_embedding, top_k=5):
    """
    Performs a pure vector search (ANN) using the DiskANN index.
    """

    search_query = {
        "query": f"""
            SELECT TOP {top_k} c.id, c.title, c.abstract, c.source_name, c.source_id,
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
    
def vector_search_source_ids(container, query_embedding, source_ids, top_k=5):
    """
    Performs a vector search filtered by a specific list of source_ids.
    """
    
    # The WHERE clause filters the space before/during the vector ranking
    search_query = {
        "query": f"""
            SELECT TOP {top_k} c.id, c.title, c.abstract, c.source_name,c.source_id, 
            VectorDistance(c.embedding, @embedding) AS SimilarityScore
            FROM c
            WHERE c.source_id IN ({','.join(['@id' + str(i) for i in range(len(source_ids))])})
            ORDER BY VectorDistance(c.embedding, @embedding)
        """,
        "parameters": [
            {"name": "@embedding", "value": query_embedding}
        ]
    }

    # Dynamically add each source_id to the parameters list
    for i, sid in enumerate(source_ids):
        search_query["parameters"].append({"name": f"@id{i}", "value": sid})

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

def count_tokens(text_list, model_encoding="cl100k_base"):

    encoding = tiktoken.get_encoding(model_encoding)
    
    total_tokens = 0
    counts = []
    for text in text_list:
        # encoding.encode converts string to a list of token integers
        tokens = encoding.encode(text)
        counts.append(len(tokens))
        
    return counts

def clean_html_string(raw_html):
    tag_re = re.compile(r'<[^>]+>')
    no_tags = tag_re.sub('', raw_html)
    cleaned = re.sub(r'\s+', ' ', no_tags).strip()
    return cleaned

def get_embedding(title,asbtract,client):

    text = clean_html_string(title) + " " + clean_html_string(asbtract)

    ntk = count_tokens([text])
    print(ntk,text)
    query_vector = embedding(text,client)


    return query_vector

def embeddings(data,client,max_tokens=8192):

    embeddings = None
    texts = []

    for d in data:
        text = ""
        title = clean_html_string(d['title'])
        abstract = clean_html_string(d['summary'])
        text = title + " " + abstract
        texts.append(text)

    counts = count_tokens(texts)

    if max(counts) > max_tokens:
        return False,embeddings

    response = client.embeddings.create(
        input=texts,
        model=EMBEDDING_MODEL
    )
    embeddings = [item.embedding for item in response.data]

    return True,embeddings


def search_all_embeddings_parallel(container, query_embeddings, source_ids, top_k=5):
    """
    Performs parallel vector searches for multiple query embeddings.
    """
    results = []
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = [
            executor.submit(vector_search_source_ids, container, embed, source_ids, top_k)
            for embed in query_embeddings
        ]
        
        for future in futures:
            try:
                results.append(future.result())
            except Exception as e:
                print(f"Parallel search failed for an embedding: {e}")
                results.append([])
                
    return results


def main():

    client = CosmosClient(DB_URL, credential=DB_KEY)
    database = client.get_database_client(DB_NAME)
    container = database.get_container_client(DB_CONTAINER_NAME)


    aiclient = AzureOpenAI(
                    api_version=os.environ['API_VERSION'],
                    azure_endpoint=os.environ['MODEL_ENDPOINT'],
                    api_key=os.environ['KEY'],
                    )


    status,es = embeddings([RECORD_01,RECORD_02,RECORD_03],aiclient)



    sources = ["efc9689c-b321-400a-bf7a-361f73e718df","e041b127-eff0-4542-a0fe-d3fc19e7165a","ad3b7f15-acaa-48fe-a679-630981b01dbf"]
    
    all_results = search_all_embeddings_parallel(container, es, sources, top_k=10)

    for i, search_results in enumerate(all_results):
        print(f"\nResults for embedding index {i}:")
        for sr in search_results:
            print("-"*50)
            print(sr['SimilarityScore'],sr['source_id'],sr['id'],sr['title'])
        print()



if __name__ == "__main__":


    main()



