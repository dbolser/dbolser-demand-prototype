#!/bin/bash

conda env remove --name demand
conda create --name demand python=3.13.0
conda activate demand
pip install -r requirements.txt
