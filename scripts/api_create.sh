# 1. Variables
RESOURCE_GROUP="Demand"
LOCATION="eastus2"
STORAGE_NAME="enginuityaistorage"  # Must be unique
APP_NAME="enginuityaiservice" # Must be unique

# 3. Create Storage Account (Required for Azure Functions)
az storage account create \
  --name $STORAGE_NAME \
  --location $LOCATION \
  --resource-group $RESOURCE_GROUP \
  --sku Standard_LRS

# 4. Create the Function App (Serverless Consumption Plan)
# --consumption-plan-location: Activates the "Pay-as-you-go" autoscaling
# --runtime python: Sets the language
# --functions-version 4: The latest stable version
az functionapp create \
  --resource-group $RESOURCE_GROUP \
  --consumption-plan-location $LOCATION \
  --runtime python \
  --runtime-version 3.12 \
  --functions-version 4 \
  --name $APP_NAME \
  --os-type Linux \
  --storage-account $STORAGE_NAME


