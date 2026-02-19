# Variables

RESOURCE_GROUP="Demand"
APP_NAME="enginuityaiservice"

# Create a key for Ashley
az functionapp keys set \
  --resource-group $RESOURCE_GROUP \
  --name $APP_NAME \
  --key-type functionKeys \
  --key-name "Dev_Key"
