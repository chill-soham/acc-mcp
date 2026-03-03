# ml/config.py
 
# TEXT_COLS = ["title", "description", "locationDetails"] 
# CAT_COLS = ["status", "assignedTo", "assignedToType"]
 
# NUM_COLS = [
#     "watchers_count",
#     "commentCount",
#     "attachmentCount",
#     "due_present",
#     "days_to_due",
#     "is_overdue",
#     "days_since_start",

# ]
 
# LABEL_COL = "priority_label"
# DATA_JSON_PATH = "data/processed/acc_issues_500.json"
# TRAIN_CSV_PATH = "data/processed/train.csv"
# MODEL_PATH = "src/ml/catboost_priority.cbm"
 


 # src/config.py
import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass


@dataclass
class Config:
    ACC_CLIENT_ID: str = os.getenv("ACC_CLIENT_ID", "")
    ACC_CLIENT_SECRET: str = os.getenv("ACC_CLIENT_SECRET", "")
    ACC_BASE_URL: str = os.getenv("ACC_BASE_URL", "https://developer.api.autodesk.com")
    APS_CALLBACK_URL: str = os.getenv("APS_CALLBACK_URL", "http://localhost:8000/auth/callback")

    # Scopes used for 3-legged auth
    ACC_SCOPES: str = os.getenv("ACC_SCOPES", "data:read account:read")

    # Required for Construction Issues API (project region)
    ACC_REGION: str = os.getenv("ACC_REGION", "US")

    # Issue fetch caching
    ISSUE_CACHE_ENABLED: bool = os.getenv("ISSUE_CACHE_ENABLED", "true").lower() == "true"
    ISSUE_CACHE_DIR: str = os.getenv("ISSUE_CACHE_DIR", "data/cache")

    # Where we store user refresh/access token (3-legged)
    USER_TOKEN_CACHE_FILE: str = os.getenv("USER_TOKEN_CACHE_FILE", ".cache/user_token.json")


cfg = Config()