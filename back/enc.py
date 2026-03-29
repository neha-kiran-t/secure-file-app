# encrypt.py - Handle file encryption
from cryptography.fernet import Fernet
import os

class Enc:
    def __init__(self):
        self.key_file = "data/key.key"
        self.key = self.get_key()
        self.cipher = Fernet(self.key)
    
    def get_key(self):
        if os.path.exists(self.key_file):
            with open(self.key_file, "rb") as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(self.key_file, "wb") as f:
                f.write(key)
            return key
    
    def enc_file(self, src, dst):
        with open(src, "rb") as f:
            data = f.read()
        enc_data = self.cipher.encrypt(data)
        with open(dst, "wb") as f:
            f.write(enc_data)
    
    def dec_file(self, src, dst):
        with open(src, "rb") as f:
            data = f.read()
        dec_data = self.cipher.decrypt(data)
        with open(dst, "wb") as f:
            f.write(dec_data)