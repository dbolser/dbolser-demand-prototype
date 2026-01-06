#!/bin/bash

# Variables
REMOTE_USER="ubuntu"  
REMOTE_HOST="demand" 

REMOTE_DIR_1="/home/ubuntu/demand/database/"  
LOCAL_DIR_1="./database/"  

REMOTE_DIR_3="/home/ubuntu/demand/"  
LOCAL_DIR_3="./"


sftp "$REMOTE_USER@$REMOTE_HOST" <<EOF
cd $REMOTE_DIR_1
lcd $LOCAL_DIR_1
mput *.py
put requirements.txt
bye
EOF

echo "Tools COMPLETE"

sftp "$REMOTE_USER@$REMOTE_HOST" <<EOF
cd $REMOTE_DIR_3
lcd $LOCAL_DIR_3
put .env
bye
EOF

echo "ENV COMPLETE"


