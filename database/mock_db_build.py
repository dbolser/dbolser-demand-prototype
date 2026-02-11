import os
import json
import sys
import argparse
from azure.cosmos import CosmosClient, PartitionKey, exceptions

from dotenv import load_dotenv

load_dotenv()

from mock_db_data import MOCK_DB

DB_URL = os.environ.get("AZURE_COSMOS_ENDPOINT")
DB_KEY = os.environ.get("AZURE_COSMOS_KEY")
DB_NAME = os.environ.get("AZURE_COMOS_DATABASE_NAME")

def get_cosmos_client():
    """
    Connects to the Azure Cosmos DB Emulator.
    If using a real Azure instance, replace URL and Key.
    """
    
    # Disable SSL verification for local emulator self-signed certs

    return CosmosClient(DB_URL, credential=DB_KEY)


def delete_mock_database(database_name="InnovationKeepDB"):
    """
    Deletes the specified database and all containers/data within it.
    """
    
    client = get_cosmos_client()

    try:
        print(f"Attempting to delete database: {database_name}...")
        client.delete_database(database_name)
        print(f"Successfully deleted: {database_name}")
        
    except exceptions.CosmosResourceNotFoundError:
        print(f"Operation failed: Database '{database_name}' does not exist.")
        
    except exceptions.CosmosHttpResponseError as e:
        print(f"An error occurred: {e.message}")

def transform_data_for_cosmos(mock_db_data):
    """
    Cosmos DB requires a list of dictionaries, and every item MUST have an 'id'.
    Your data uses sets and dict-of-dicts, so we must normalize it.
    """
    prepared_data = {
        "orgs": [],
        "records": [],
        "portfolios": [],
        "reports": [],
        "analysis": [],
        "sources":[],
        "reporttypes":[]
    }

    # 1. Transform ORGS (Set -> List of Objects)
    for org_uuid in mock_db_data["orgs"]:
        prepared_data["orgs"].append({
            "id": org_uuid,
            "type": "organization"
        })

    # 2. Transform RECORDS (Dict of Dicts -> List of Dicts with injected 'id')
    for uuid, data in mock_db_data["records"].items():
        doc = data.copy()
        doc["id"] = uuid
        doc["doc_type"] = "record"
        prepared_data["records"].append(doc)

    # 3. Transform PORTFOLIOS
    for uuid, data in mock_db_data["portfolios"].items():
        doc = data.copy()
        doc["id"] = uuid
        doc["doc_type"] = "portfolio"
        prepared_data["portfolios"].append(doc)

    # 4. Transform REPORTS
    for uuid, data in mock_db_data["reports"].items():
        doc = data.copy()
        doc["id"] = uuid
        doc["doc_type"] = "report"
        prepared_data["reports"].append(doc)

    # 5. Transform ANALYSIS
    for uuid, data in mock_db_data["analysis"].items():
        doc = data.copy()
        doc["id"] = uuid
        doc["doc_type"] = "analysis"
        prepared_data["analysis"].append(doc)

    #6. Transform DEMAND sources
    for uuid,data in mock_db_data['sources'].items():
        doc = data.copy()
        doc["id"] = uuid
        doc["doc_type"] = "sources"
        prepared_data["sources"].append(doc)

    #7. Transform Report Types
    for uuid,data in mock_db_data['reporttypes'].items():
        doc = data.copy()
        doc["id"] = uuid
        doc["doc_type"] = "reporttypes"
        prepared_data["reporttypes"].append(doc)

    return prepared_data

def seed_database(data,database_name):
    client = get_cosmos_client()
    
    # 1. Create Database
    try:
        database = client.create_database(id=database_name)
        print(f"Created Database: {database_name}")
    except exceptions.CosmosResourceExistsError:
        database = client.get_database_client(database_name)
        print(f"Database {database_name} already exists.")

    # 2. Create Containers and Upsert Data
    # We will create a container for each key in our prepared data
    
    for container_name, items in data.items():
        try:
            # We use /id as partition key for simplicity in this mock
            container = database.create_container(
                id=container_name, 
                partition_key=PartitionKey(path="/id")
            )
            print(f"Created Container: {container_name}")
        except exceptions.CosmosResourceExistsError:
            container = database.get_container_client(container_name)
            print(f"Container {container_name} already exists.")

        # 3. Upsert Items
        print(f"--- Seeding {container_name} ({len(items)} items) ---")
        for item in items:
            container.upsert_item(item)
            print(f"   Upserted {item['id']}")

def main():

    parser = argparse.ArgumentParser(
        description="Azure Cosmos DB Mock Manager",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python script.py seed     # Initializes and populates the DB
  python script.py delete   # Wipes the entire database
        """
    )

    # Add positional argument for the action
    parser.add_argument(
        'action', 
        choices=['seed', 'delete'], 
        help="The action you want to perform on the database."
    )

    # Parse arguments
    args = parser.parse_args()

    if args.action == 'seed':
        if 'MOCK_DB' not in globals():
            print("Error: MOCK_DB dictionary not found in the script script.")
            sys.exit(1)
            
        formatted_data = transform_data_for_cosmos(MOCK_DB)
        seed_database(formatted_data,DB_NAME) # You'll need to update seed_database to accept db_name
        print("\nSUCCESS: Mock Cosmos DB environment is ready.")

    elif args.action == 'delete':
        print(f"--- Action: Deleting {DB_NAME} ---")
        delete_mock_database(DB_NAME)

if __name__ == "__main__":
    main()