#!/bin/bash

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run installation steps first."
    exit 1
fi

# Activate venv and run script
source venv/bin/activate
python anti_richard.py
