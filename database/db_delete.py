from azure.cosmos import CosmosClient, exceptions

from dotenv import load_dotenv
import os

load_dotenv()

URL = os.environ.get("AZURE_COSMOS_ENDPOINT")
KEY = os.environ.get("AZURE_COSMOS_KEY")
DATABASE_NAME = os.environ.get("AZURE_COMOS_DATABASE_NAME")
CONTAINER_NAME = "grants"

client = CosmosClient(URL, KEY)
database = client.get_database_client(DATABASE_NAME)
container = database.get_container_client(CONTAINER_NAME)

# 1. Define the query
query = "SELECT c.id, c.partitionKeyField FROM c WHERE c.source_name = 'UKIR'"

try:
    # 2. Execute the query
    # Note: Replace 'partitionKeyField' with the actual name of your Partition Key
    items = list(container.query_items(query=query, enable_cross_partition_query=True))
    
    print(f"Found {len(items)} records to delete.")

    # 3. Loop and delete
    for item in items:
        container.delete_item(item=item['id'], partition_key="ad3b7f15-acaa-48fe-a679-630981b01dbf")
        print(f"Deleted item ID: {item['id']}")

        #print(item)

    print("Operation complete.")

except exceptions.CosmosHttpResponseError as e:
    print(f"An error occurred: {e.message}")