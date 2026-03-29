# database.py - Handle all database operations
import sqlite3
from set import Cfg

class DB:
    def __init__(self):
        self.conn = sqlite3.connect(Cfg.DB_NAME)
        self.setup()
    
    def setup(self):
        cur = self.conn.cursor()
        
        # Users table
        cur.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT UNIQUE,
                email TEXT,
                pass TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Files table
        cur.execute('''
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY,
                file_id TEXT UNIQUE,
                old_name TEXT,
                enc_path TEXT,
                size INTEGER,
                owner_id INTEGER,
                up_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Shares table
        cur.execute('''
            CREATE TABLE IF NOT EXISTS shares (
                id INTEGER PRIMARY KEY,
                file_id TEXT,
                user_id INTEGER,
                perm TEXT DEFAULT 'read'
            )
        ''')
        
        self.conn.commit()
    
    # User functions
    def add_user(self, name, email, pwd):
        cur = self.conn.cursor()
        cur.execute("INSERT INTO users (name, email, pass) VALUES (?,?,?)", 
                   (name, email, pwd))
        self.conn.commit()
        return cur.lastrowid
    
    def get_user(self, name):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM users WHERE name = ?", (name,))
        row = cur.fetchone()
        if row:
            return {"id": row[0], "name": row[1], "email": row[2], "pass": row[3]}
        return None
    
    def get_user_by_id(self, uid):
        cur = self.conn.cursor()
        cur.execute("SELECT id, name, email FROM users WHERE id = ?", (uid,))
        row = cur.fetchone()
        if row:
            return {"id": row[0], "name": row[1], "email": row[2]}
        return None
    
    # File functions
    def save_file(self, fid, old_name, enc_path, size, owner):
        cur = self.conn.cursor()
        cur.execute("INSERT INTO files (file_id, old_name, enc_path, size, owner_id) VALUES (?,?,?,?,?)",
                   (fid, old_name, enc_path, size, owner))
        self.conn.commit()
    
    def get_user_files(self, uid):
        cur = self.conn.cursor()
        cur.execute("SELECT file_id, old_name, size, up_time FROM files WHERE owner_id = ? ORDER BY up_time DESC", (uid,))
        rows = cur.fetchall()
        return [{"id": r[0], "name": r[1], "size": r[2], "time": r[3]} for r in rows]
    
    def get_file(self, fid):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM files WHERE file_id = ?", (fid,))
        row = cur.fetchone()
        if row:
            return {"id": row[1], "name": row[2], "path": row[3], "size": row[4], "owner": row[5]}
        return None
    
    def share_file(self, fid, uid, perm):
        cur = self.conn.cursor()
        cur.execute("INSERT OR REPLACE INTO shares (file_id, user_id, perm) VALUES (?,?,?)",
                   (fid, uid, perm))
        self.conn.commit()
    
    def has_access(self, fid, uid):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM shares WHERE file_id = ? AND user_id = ?", (fid, uid))
        return cur.fetchone() is not None
    
    def del_file(self, fid):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM shares WHERE file_id = ?", (fid,))
        cur.execute("DELETE FROM files WHERE file_id = ?", (fid,))
        self.conn.commit()
    
    def close(self):
        self.conn.close()