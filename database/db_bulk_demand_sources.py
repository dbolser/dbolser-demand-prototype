from dotenv import load_dotenv
import os
import json
import sys
import argparse
from azure.cosmos import CosmosClient, PartitionKey, exceptions
import numpy

DB_URL = os.environ.get("AZURE_COSMOS_ENDPOINT")
DB_KEY = os.environ.get("AZURE_COSMOS_KEY")
DB_NAME = os.environ.get("AZURE_COMOS_DATABASE_NAME")

DATASOURCES = './database/data_sources.json'


def get_bulk_data_sources(datasources=DATASOURCES):

    with open(datasources, 'r') as f:
        data = json.load(f)

    return data



def main():

    datasources = get_bulk_data_sources()

    for id,doc in datasources.items():

        print(id)
        print()
        print(doc)

if __name__ == "__main__":
    main()