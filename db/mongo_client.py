from pymongo import MongoClient, ASCENDING, TEXT
from pymongo.errors import ConnectionFailure
from config.settings import settings

class MongoDBClient:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._client = None
        return cls._instance
    
    def connect(self):
        if self._client is None:
            self._client = MongoClient(settings.MONGO_URI, serverSelectionTimeoutMS=5000)
            try:
                self._client.admin.command('ping')
            except ConnectionFailure:
                raise Exception("MongoDB connection failed. Is the server running?")
        return self._client[settings.DB_NAME]
    
    def get_collection(self):
        db = self.connect()
        return db[settings.COLLECTION_NAME]
    
    def setup_indexes(self):
        coll = self.get_collection()
        coll.create_index([
            ("class", ASCENDING), 
            ("subject", ASCENDING), 
            ("chapter_no", ASCENDING)
        ])
        coll.create_index([
            ("keywords", TEXT), 
            ("text", TEXT), 
            ("topic", TEXT)
        ], {
            "weights": {"keywords": 10, "topic": 5, "text": 1},
            "name": "vectorless_search_idx",
            "default_language": "english"
        })
        print("[MongoDB] Indexes ensured.")

db_client = MongoDBClient()