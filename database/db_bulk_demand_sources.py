from dotenv import load_dotenv
import os
import json
import ijson
import sys
import argparse
from azure.cosmos import CosmosClient, PartitionKey, exceptions
import numpy as np 
from glom import glom

DB_URL = os.environ.get("AZURE_COSMOS_ENDPOINT")
DB_KEY = os.environ.get("AZURE_COSMOS_KEY")
DB_NAME = os.environ.get("AZURE_COMOS_DATABASE_NAME")

DATASOURCES = './data/data_sources.json'


def get_bulk_data_sources(datasources=DATASOURCES):

    with open(datasources, 'r') as f:
        data = json.load(f)

    return data

class datasource:

    def __init__(self,doc):

        self.records = []
        self.vectors = []
        metdata = doc['metadata']
        self.path_records = metdata['path_records']
        self.path_vectors = metdata['path_vectors']
        self.key_title = metdata['key_title']
        self.key_abstract = metdata['key_abstract']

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
        
    def stream_records(self):

        with open(self.path_records, 'rb') as f_json, \
            np.load(self.path_vectors, mmap_mode='r') as npz_archive:
            np_data = npz_archive['embeddings']
            json_items = ijson.items(f_json, 'item')
            for i, (json_rec, np_rec) in enumerate(zip(json_items, np_data)):

                title = glom(json_rec, self.key_title, default='N/A')
                abstract = glom(json_rec, self.key_abstract, default='N/A')

                yield i,title,abstract, np_rec

    def get_record(self,target_index):

        r = self.get_single_record(target_index)
        e = self.get_single_embedding(target_index)

        title = glom(r, self.key_title, default='N/A')
        abstract = glom(r, self.key_abstract, default='N/A')

        return title,abstract,e




def main():

    datasources = get_bulk_data_sources()

    keys = list(datasources.keys())

    doc = datasources[keys[0]]


    j = 0

    for i,doc in datasources.items():

        ds = datasource(doc)

        for i,t,a,e in ds.stream_records():

            print(j,t)

            j = j + 1





if __name__ == "__main__":
    main()