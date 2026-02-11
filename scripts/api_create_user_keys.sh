# Variables

RESOURCE_GROUP="Demand"
APP_NAME="functestapp4608"

# Create a key for Ashley
az functionapp keys set \
  --resource-group $RESOURCE_GROUP \
  --name $APP_NAME \
  --key-type functionKeys \
  --key-name "User_Ashley_Key"

# Create a key for Frontend Developer
az functionapp keys set \
  --resource-group $RESOURCE_GROUP \
  --name $APP_NAME \
  --key-type functionKeys \
  --key-name "User_Frontend_Key"