#!/bin/bash
pip install -r requirements.txt
uvicorn core.main:app --host 0.0.0.0 --port 8000 & 
streamlit run dashboard/app.py