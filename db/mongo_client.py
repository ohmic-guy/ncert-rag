"""MongoDB client helpers."""

from pymongo import MongoClient

from config.settings import get_settings


def get_mongo_client() -> MongoClient:
    settings = get_settings()
    return MongoClient(settings.mongo_uri)
