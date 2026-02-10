# 1. Variables
RESOURCE_GROUP="Demand"
LOCATION="eastus"
STORAGE_NAME="functeststore$RANDOM"  # Must be unique
APP_NAME="functestapp$RANDOM" # Must be unique

# 2. Create Resource Group
az group create --name $RESOURCE_GROUP --location $LOCATION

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
  --runtime-version 3.10 \
  --functions-version 4 \
  --name $APP_NAME \
  --os-type Linux \
  --storage-account $STORAGE_NAME

# 5. Deploy your local code to Azure
# (Make sure you are inside the 'azure-func-secure' folder)
func azure functionapp publish $APP_NAME

