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

load_dotenv()

DB_URL = os.environ.get("AZURE_COSMOS_ENDPOINT")
DB_KEY = os.environ.get("AZURE_COSMOS_KEY")
DB_NAME = os.environ.get("AZURE_COMOS_DATABASE_NAME")

DB_CONTAINER_NAME = "grants"

DATASOURCES = './data/data_sources.json'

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

def test_get_data():

    datasources = get_bulk_data_sources()
    keys = list(datasources.keys())
    sid = keys[0]
    doc = datasources[sid]
    ds = datasource(doc,sid)
    record = ds.get_record(0) 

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

def upload_batch(container_name,index,batchsize):

    client = CosmosClient(DB_URL, credential=DB_KEY)
    database = client.get_database_client(DB_NAME)
    container = database.get_container_client(container_name)

    datasources = get_bulk_data_sources()
    keys = list(datasources.keys())
    sid = keys[index]

    doc = datasources[sid]
    ds = datasource(doc,sid)

    count = 0

    for record in tqdm(ds.stream_records(), total=batchsize, desc="Uploading"):

        container.upsert_item(record)
        count = count + 1
        if count >= batchsize:
            break

    return


#build_vector_db(DB_CONTAINER_NAME)

    
#Asynchronious upload 
   
import asyncio
from azure.cosmos.aio import CosmosClient
import uuid
from tqdm.asyncio import tqdm

# 1. Fixed the Bulk Upload Function
async def bulk_upload(container, ds, batchsize):
    tasks = []
    count = 0

    for record in ds.stream_records():

        tasks.append(container.upsert_item(record))

        count = count + 1
        if count >= batchsize:
            break

    # 2. This executes all network requests in parallel
    await asyncio.gather(*tasks)

async def bulk_upload_with_progress(container, ds, batchsize):
    tasks = []
    count = 0
    for record in ds.stream_records():
        tasks.append(container.upsert_item(record))
        count = count + 1
        if count >= batchsize:
            break

    for f in tqdm.as_completed(tasks, total=len(tasks), desc="Processing Batch"):
        await f

async def main():

    batchsize = 50

    datasources = get_bulk_data_sources()
    keys = list(datasources.keys())
    sid = keys[0]

    doc = datasources[sid]
    DS = datasource(doc,sid)

    N = DS.get_N()

    NBATCHS = int(N/batchsize) + 1
    NBATCHS*batchsize

    print(N, NBATCHS*batchsize)

    for i in tqdm(range(0,NBATCHS)):

        async with CosmosClient(DB_URL, DB_KEY,) as client:
            database = client.get_database_client(DB_NAME)
            container = database.get_container_client(DB_CONTAINER_NAME)
            
            await bulk_upload(container, DS, batchsize)

if __name__ == "__main__":

    asyncio.run(main())