RESOURCE_GROUP="Demand"
APP_NAME="enginuityaiservice"

az functionapp keys list \
  --resource-group $RESOURCE_GROUP \
  --name $APP_NAME 