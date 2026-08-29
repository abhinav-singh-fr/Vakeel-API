from pymongo import MongoClient
from app.config import MONGODB_URI

client = MongoClient(MONGODB_URI)
db = client["mydb"]

# collections
contracts_collection = db["contracts"]
analysis_collection = db["analysis"]


def init_db():
    # Remove stale custom indexes created earlier from the broken contract_id / analysis_id setup.
    for collection, index_name in (
        (contracts_collection, "contract_id_1"),
        (analysis_collection, "analysis_id_1"),
    ):
        try:
            collection.drop_index(index_name)
        except Exception:
            pass
        

