from pymongo import MongoClient
from app.config import MONGODB_URI

client = MongoClient(MONGODB_URI)
db = client["mydb"]

# collections
contracts_collection = db["contracts"]
analysis_collection = db["analysis"]

def init_db():
    # Create indexes for collections if they don't exist
    contracts_collection.create_index("contract_id", unique=True)
    analysis_collection.create_index("analysis_id", unique=True)

