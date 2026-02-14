from dotenv import load_dotenv
import os
import json
import ijson
import sys
import argparse
from azure.cosmos import CosmosClient, PartitionKey, exceptions
import numpy as np 
from glom import glom
import uuid

DB_URL = os.environ.get("AZURE_COSMOS_ENDPOINT")
DB_KEY = os.environ.get("AZURE_COSMOS_KEY")
DB_NAME = os.environ.get("AZURE_COMOS_DATABASE_NAME")

DATASOURCES = './data/data_sources.json'

def get_cosmos_client():
    
    """
    Connects to the Azure Cosmos DB Emulator.
    If using a real Azure instance, replace URL and Key.
    """
    
    return CosmosClient(DB_URL, credential=DB_KEY)

def get_bulk_data_sources(datasources=DATASOURCES):

    with open(datasources, 'r') as f:
        data = json.load(f)

    return data

class datasource:

    def __init__(self,doc,source_id):

        self.source_metadata = doc['metadata']
        self.path_records = self.source_metadata['path_records']
        self.path_vectors = self.source_metadata['path_vectors']
        self.key_title = self.source_metadata['key_title']
        self.key_abstract = self.source_metadata['key_abstract']
        self.source_id = source_id
        self.source_name = doc['name']

    def get_single_record(self, target_index):
        with open(self.path_records, 'rb') as f:
            records = ijson.items(f, 'item') 
            for i, record in enumerate(records):
                if i == target_index:
                    return record
                if i > target_index:
                    break
        return None
    
    def get_single_embedding(self, target_index):
        with np.load(self.path_vectors, mmap_mode='r') as archive:
            return archive['embeddings'][target_index]
        

    def transform(self,r,e):

        title = glom(r, self.key_title, default='N/A')
        abstract = glom(r, self.key_abstract, default='N/A')

        record = {
            "id":str(uuid.uuid4()),
            "doc_type":"demand",
            "source_id":self.source_id,
            "source_name":self.source_name,
            "source_category":self.source_metadata['category'],
            "title":title,
            "abstract":abstract,
            "original":r,
            "embedding":e.tolist(),
            "summarized":False,
            "summary":None,
            }
        
        return record 
        
    def stream_records(self):

        with open(self.path_records, 'rb') as f_json, \
            np.load(self.path_vectors, mmap_mode='r') as npz_archive:
            np_data = npz_archive['embeddings']
            json_items = ijson.items(f_json, 'item')
            for i, (json_rec, np_rec) in enumerate(zip(json_items, np_data)):
                yield self.transform(json_rec,np_rec)


    def get_record(self,target_index):

        r = self.get_single_record(target_index)
        e = self.get_single_embedding(target_index)

        return self.transform(r,e)
    

def build_vector_db():

    client = CosmosClient("AZURE_COSMOS_ENDPOINT", "AZURE_COSMOS_KEY")
    database = client.get_database_client("AZURE_COMOS_DATABASE_NAME")

    # 2. Define Vector Embedding Policy
    # Describes the vector data (path, dimensions, and math function)
    vector_embedding_policy = {
        "vectorEmbeddings": [
            {
                "path": "/embedding",
                "dataType": "float32",
                "distanceFunction": "cosine",
                "dimensions": 1536
            }
        ]
    }

    # 3. Define Full Text Policy
    # Describes which string fields will be searchable by keywords
    full_text_policy = {
        "defaultLanguage": "en-US",
        "fullTextPaths": [
            {
                "path": "/description",
                "language": "en-US"
            }
        ]
    }

    # 4. Define Indexing Policy
    # Tells Cosmos DB how to build the physical search indexes
    indexing_policy = {
        "indexingMode": "consistent",
        "automatic": True,
        "includedPaths": [
            {"path": "/*"}
        ],
        "excludedPaths": [
            {"path": "/embedding/*"} # Vectors are indexed separately
        ],
        "vectorIndexes": [
            {"path": "/embedding", "type": "diskANN"}
        ],
        "fullTextIndexes": [
            {"path": "/title"},
            {"path": "/abstract"}
        ]
    }

    # 5. Create the Container
    try:
        container = database.create_container_if_not_exists(
            id="HybridProducts",
            partition_key=PartitionKey(path="/category"),
            indexing_policy=indexing_policy,
            vector_embedding_policy=vector_embedding_policy,
            full_text_policy=full_text_policy,
            offer_throughput=400
        )
        print("Container 'HybridProducts' created with Hybrid Search policies.")

    except exceptions.CosmosHttpResponseError as e:
        print(f"Error creating container: {e.message}")



    container = database.create_container_if_not_exists(
        id="VectorStore",
        partition_key=PartitionKey(path="/category"),
        indexing_policy=indexing_policy,
        vector_embedding_policy=vector_embedding_policy
    )

def main():

    datasources = get_bulk_data_sources()

    keys = list(datasources.keys())

    doc = datasources[keys[0]]
    sid = keys[0]

    ds = datasource(doc,sid)
    record = ds.get_record(0)

    print(record)

if __name__ == "__main__":
    main()

