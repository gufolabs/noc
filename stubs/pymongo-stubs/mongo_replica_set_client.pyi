# Third-party modules
from pymongo import mongo_client

class MongoReplicaSetClient(mongo_client.MongoClient): ...
