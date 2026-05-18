from typing import Any
from pymongo import AsyncMongoClient, MongoClient
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.database import Database

from app.core.config import settings


# Async client
_async_client = None


def get_mongo_client_async() -> AsyncMongoClient:
    """Returns a singleton instance of AsyncMongoClient."""
    global _async_client
    if not _async_client:
        _async_client = AsyncMongoClient(
            settings.mongodb_uri,
            appname=settings.app_name,
            maxPoolSize=100,
            minPoolSize=10,
            retryWrites=True,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=10000,
        )
    return _async_client


async def close_mongo_client_async():
    """Closes the AsyncMongoClient instance if it exists."""
    global _async_client
    if _async_client:
        await _async_client.close()
        _async_client = None


def get_mongo_db_async() -> AsyncDatabase:
    """Returns the AsyncDatabase instance for the configured database name."""
    client = get_mongo_client_async()
    return client[settings.mongodb_database_name]


# Sync client
_sync_client = None


def get_mongo_client_sync() -> MongoClient:
    """Returns a singleton instance of MongoClient."""
    global _sync_client
    if not _sync_client:
        _sync_client = MongoClient(
            settings.mongodb_uri,
            appname=settings.app_name,
            maxPoolSize=100,
            minPoolSize=10,
            retryWrites=True,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=10000,
        )
    return _sync_client


def close_mongo_client_sync():
    """Closes the MongoClient instance if it exists."""
    global _sync_client
    if _sync_client:
        _sync_client.close()
        _sync_client = None


def get_mongo_db_sync() -> Database:
    """Returns the Database instance for the configured database name."""
    client = get_mongo_client_sync()
    return client[settings.mongodb_database_name]


async def mongo_server_info() -> dict[str, Any] | None:
    """Returns MongoDB server information, or an error message if connection fails."""

    result = {'connected': False, 'version': None}
    try:
        client = get_mongo_client_async()
        ping = await client.admin.command('ping')
        if not ping.get('ok') == 1.0:
            result['error'] = "MongoDB ping failed"
        server_info = await client.server_info()
        result['connected'] = True
        result['version'] = server_info['version']
    except Exception as e:
        result['error'] = f"MongoDB connection error: {e}"

    return result
