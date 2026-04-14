"""
MongoDB Connection Utility
"""
from pymongo import MongoClient
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class MongoDBConnection:
    """
    MongoDB connection helper
    """
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            try:
                db_settings = settings.DATABASES['default']
                client_settings = db_settings.get('CLIENT', {})
                
                connection_string = f"mongodb://{client_settings.get('host', 'localhost')}:{client_settings.get('port', 27017)}/"
                
                self._client = MongoClient(connection_string)
                self.db = self._client[db_settings['NAME']]
                
                logger.info("MongoDB connection established")
            except Exception as e:
                logger.error(f"MongoDB connection failed: {str(e)}")
    
    def get_collection(self, collection_name):
        """
        Get MongoDB collection
        """
        return self.db[collection_name]
    
    def close(self):
        """
        Close MongoDB connection
        """
        if self._client:
            self._client.close()
            logger.info("MongoDB connection closed")


# Singleton instance
mongo_db = MongoDBConnection()
