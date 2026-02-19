RESOURCE_GROUP="Demand"
APP_NAME="enginuityaiservice"

cd ./backend

func azure functionapp publish $APP_NAME

az functionapp config appsettings set -n $APP_NAME -g $RESOURCE_GROUP --settings @remote.settings.json