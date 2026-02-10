RESOURCE_GROUP="Demand"
APP_NAME="functestapp4608"

#az functionapp keys list --resource-group Demand --name functestapp4608

az functionapp keys list \
  --resource-group $RESOURCE_GROUP \
  --name $APP_NAME 