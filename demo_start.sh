#!/bin/bash

# Variables
REMOTE_USER="ubuntu"  
REMOTE_HOST="demand" 
REMOTE_DIR_1="/home/ubuntu/demand/"  

ssh -t "$REMOTE_USER@$REMOTE_HOST" "

    cd $REMOTE_DIR_1
    source /home/ubuntu/demand/venv/bin/activate
    nohup python ./backend/main.py > demo.log 2>&1 &
    PID=\$!
    echo \"Started backend (PID: \$PID)\"

"



