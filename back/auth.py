# auth.py - JWT token handling
import jwt
import time
from set import Cfg

class Auth:
    def __init__(self):
        self.secret = Cfg.SEC_KEY
    
    def make_token(self, uid, name):
        payload = {
            "uid": uid,
            "name": name,
            "exp": time.time() + 86400  # 24 hours
        }
        return jwt.encode(payload, self.secret, algorithm="HS256")
    
    def check_token(self, token):
        try:
            data = jwt.decode(token, self.secret, algorithms=["HS256"])
            return data
        except:
            return None