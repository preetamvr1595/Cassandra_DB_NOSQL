import os
from cassandra.cluster import Cluster
from pymongo import MongoClient

# Environment variables could be used here
CASSANDRA_HOST = os.getenv("CASSANDRA_HOST", "127.0.0.1")
KEYSPACE = "smart_city"

MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017/")
MONGO_DB_NAME = "smart_city"

class Database:
    def __init__(self):
        self.cassandra_session = None
        self.mongo_db = None

    def connect(self):
        # Cassandra Connection
        try:
            cluster = Cluster([CASSANDRA_HOST])
            self.cassandra_session = cluster.connect(KEYSPACE)
            print("Connected to Cassandra successfully")
        except Exception as e:
            print(f"Warning: Could not connect to Cassandra. Is it running? Error: {e}")
            self.cassandra_session = None

        # MongoDB Connection
        try:
            client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
            client.admin.command('ping')
            self.mongo_db = client[MONGO_DB_NAME]
            print("Connected to MongoDB successfully")
        except Exception as e:
            print(f"Warning: Could not connect to MongoDB. Is it running? Error: {e}")
            self.mongo_db = None

    def get_cassandra(self):
        return self.cassandra_session

    def get_mongo(self):
        return self.mongo_db

db = Database()
