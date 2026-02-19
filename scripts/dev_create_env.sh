#!/bin/bash
cd ./backend
conda env remove --name enginuityservice
conda create --name enginuityservice python=3.12.12
conda activate enginuityservice
pip install -r requirements.txt

