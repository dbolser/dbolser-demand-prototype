RESOURCE_GROUP="Demand"
APP_NAME="functestapp4608"

cd ./backend

func azure functionapp publish $APP_NAME --python

az functionapp config appsettings set -n $APP_NAME -g $RESOURCE_GROUP --settings @remote.settings.json