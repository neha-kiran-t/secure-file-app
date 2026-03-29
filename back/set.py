# config.py - All settings in one place
import os

class Cfg:
    SEC_KEY = "my-super-secret-key-change-this-12345"
    UP_DIR = "up"
    ENC_DIR = "enc"
    DB_NAME = "data/app.db"
    MAX_SIZE = 16 * 1024 * 1024
    
    # Create folders if not exist
    os.makedirs(UP_DIR, exist_ok=True)
    os.makedirs(ENC_DIR, exist_ok=True)
    os.makedirs("data", exist_ok=True)