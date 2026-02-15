from dotenv import load_dotenv
import os
import json
import ijson
import sys
import argparse
import numpy as np 
from glom import glom
import uuid
from azure.cosmos import CosmosClient, PartitionKey, exceptions
from tqdm import tqdm
import asyncio
from decimal import Decimal
from datetime import datetime, date

load_dotenv()

DB_URL = os.environ.get("AZURE_COSMOS_ENDPOINT")
DB_KEY = os.environ.get("AZURE_COSMOS_KEY")
DB_NAME = os.environ.get("AZURE_COMOS_DATABASE_NAME")

DB_CONTAINER_NAME = "grants"

DATASOURCES = './data/data_sources.json'

def process_decimals(obj):
    """
    Recursively finds Decimal objects in a dict or list 
    and converts them to floats.
    """
    if isinstance(obj, list):
        return [process_decimals(i) for i in obj]
    elif isinstance(obj, dict):
        return {k: process_decimals(v) for k, v in obj.items()}
    elif isinstance(obj, Decimal):
        return float(obj)
    return obj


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
        
    def get_N(self):
        with np.load(self.path_vectors, mmap_mode='r') as archive:
            return len(archive['embeddings'])
        
    def transform(self,r,e):

        title = glom(r, self.key_title, default='N/A')
        abstract = glom(r, self.key_abstract, default='N/A')

        r_safe = process_decimals(r)

        record = {
            "id":str(uuid.uuid4()),
            "doc_type":"demand",
            "source_id":self.source_id,
            "source_name":self.source_name,
            "source_category":self.source_metadata['category'],
            "title":title,
            "abstract":abstract,
            "original":r_safe,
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

def test_get_data():

    datasources = get_bulk_data_sources()
    keys = list(datasources.keys())
    sid = keys[2]
    doc = datasources[sid]
    ds = datasource(doc,sid)


    i = 6
    record = ds.get_record(i)

    original = record['original']

    print(original)

    original_safe = process_decimals(original)

    json_dumped = json.dumps(original_safe, separators=(",", ":"))


    print()

    print(original_safe)

    print()

    print(json_dumped)    


    return 

def build_vector_db(container_name):

    client = CosmosClient(DB_URL, credential=DB_KEY)

    database = client.get_database_client(DB_NAME)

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

    full_text_policy = {
        "defaultLanguage": "en-US",
        "fullTextPaths": [
            {"path": "/title","language": "en-US"},
            {"path": "/abstract","language": "en-US"}
        ]
    }

    indexing_policy = {
        "indexingMode": "consistent",
        "automatic": True,
        "includedPaths": [
            {"path": "/*"}
        ],
        "excludedPaths": [
            {"path": "/embedding/*"},
            {"path": "/original/*"}  
        ],
        "vectorIndexes": [
            {"path": "/embedding", "type": "diskANN"}
        ],
        "fullTextIndexes": [
            {"path": "/title"},
            {"path": "/abstract"}
        ]
    }

    try:
        container = database.create_container_if_not_exists(
            id=container_name,
            partition_key=PartitionKey(path="/source_id"),
            indexing_policy=indexing_policy,
            vector_embedding_policy=vector_embedding_policy,
            full_text_policy=full_text_policy
        )
        print("Container 'HybridProducts' created with Hybrid Search policies.")

    except exceptions.CosmosHttpResponseError as e:
        print(f"Error creating container: {e.message}")

    return

def upload_data(container_name,document):

    client = CosmosClient(DB_URL, credential=DB_KEY)
    database = client.get_database_client(DB_NAME)
    container = database.get_container_client(container_name)
    container.upsert_item(document)

    return

def upload_batch(container_name,index,batchsize=None):

    client = CosmosClient(DB_URL, credential=DB_KEY)
    database = client.get_database_client(DB_NAME)
    container = database.get_container_client(container_name)

    datasources = get_bulk_data_sources()
    keys = list(datasources.keys())
    sid = keys[index]

    doc = datasources[sid]
    ds = datasource(doc,sid)

    N = ds.get_N()

    if batchsize == None:
        for record in tqdm(ds.stream_records(), total=N, desc="Uploading"):
            container.upsert_item(record)
    else:

        count = 0
        for record in tqdm(ds.stream_records(), total=batchsize, desc="Uploading"):

            container.upsert_item(record)
            count = count + 1
            if count >= batchsize:
                break

    return


#build_vector_db(DB_CONTAINER_NAME)
 
#Asynchronious upload 
   
def upload_all():
    
    from azure.cosmos.aio import CosmosClient

    async def upload_batch_async(container_name, batch):
        # Use the async client
        client = CosmosClient(DB_URL, credential=DB_KEY)
        database = client.get_database_client(DB_NAME)
        container = database.get_container_client(container_name)


        tasks = []
        count = 0

        async with client: # Ensures the client connection pool is closed properly
            for record in batch:
                
                # Create a task for each upsert (don't await it yet)
                task = asyncio.create_task(container.upsert_item(record))
                tasks.append(task)
                count += 1

            # This line executes all upserts in parallel
            await asyncio.gather(*tasks)

    index = 2
    batchsize = 40

    datasources = get_bulk_data_sources()
    keys = list(datasources.keys())
    sid = keys[index]
    
    doc = datasources[sid]
    ds = datasource(doc, sid)
    N = ds.get_N()

    batch = []
    for record in tqdm(ds.stream_records(), total=N, desc="Uploading"):
        batch.append(record)
        if len(batch) ==  batchsize:
            asyncio.run(upload_batch_async(DB_CONTAINER_NAME,batch))
            batch = []

    if len(batch) > 0:
        asyncio.run(upload_batch_async(DB_CONTAINER_NAME,batch))

    return


# To run the whole process:
if __name__ == "__main__":

    
    upload_all()

    #test_get_data()


