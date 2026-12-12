import os
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

@st.cache_resource
def get_engine(db_key: str):
    prefix = db_key.upper()
    host = os.getenv(f"{prefix}_HOST", "localhost")
    port = os.getenv(f"{prefix}_PORT", "3306")
    user = os.getenv(f"{prefix}_USER", "root")
    password = os.getenv(f"{prefix}_PASSWORD", "")
    dbname = os.getenv(f"{prefix}_NAME", db_key)
    url = f"mysql+pymysql://{user}:{password}@{host}:{port}/{dbname}"
    return create_engine(url, pool_pre_ping=True)

@st.cache_data(ttl=600)
def run_query(db_key: str, query: str, params: dict = None) -> pd.DataFrame:
    engine = get_engine(db_key)
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn, params=params or {})