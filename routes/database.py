from flask import Blueprint
import psycopg2
import os
from psycopg2.extras import RealDictCursor


database = Blueprint("database", __name__)

def get_db():
    return psycopg2.connect(os.getenv("DATABASE_URL"), cursor_factory=RealDictCursor)
