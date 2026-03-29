# app.py - Main Flask application
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from functools import wraps
import uuid
import os
from set import Cfg
from db import DB
from enc import Enc
from auth import Auth

app = Flask(__name__)
CORS(app)
bcrypt = Bcrypt(app)

db = DB()
enc = Enc()
auth = Auth()

# Auth decorator
def need_token(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization")
        if not token:
            return jsonify({"error": "No token"}), 401
        
        token = token.replace("Bearer ", "")
        user = auth.check_token(token)
        if not user:
            return jsonify({"error": "Invalid token"}), 401
        
        return f(user, *args, **kwargs)
    return decorated

# ============ API ENDPOINTS ============

@app.route("/ping", methods=["GET"])
def ping():
    """Test if server is running"""
    return jsonify({"status": "ok", "message": "Server is running"})

@app.route("/reg", methods=["POST"])
def reg():
    """Register new user"""
    try:
        data = request.json
        name = data.get("name")
        email = data.get("email")
        pwd = data.get("pwd")
        
        if not name or not email or not pwd:
            return jsonify({"error": "Missing fields"}), 400
        
        if db.get_user(name):
            return jsonify({"error": "User exists"}), 400
        
        hashed = bcrypt.generate_password_hash(pwd).decode("utf-8")
        uid = db.add_user(name, email, hashed)
        token = auth.make_token(uid, name)
        
        return jsonify({
            "msg": "Registered",
            "token": token,
            "uid": uid,
            "name": name
        }), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/login", methods=["POST"])
def login():
    """Login user"""
    try:
        data = request.json
        name = data.get("name")
        pwd = data.get("pwd")
        
        user = db.get_user(name)
        if not user:
            return jsonify({"error": "Wrong credentials"}), 401
        
        if not bcrypt.check_password_hash(user["pass"], pwd):
            return jsonify({"error": "Wrong credentials"}), 401
        
        token = auth.make_token(user["id"], user["name"])
        
        return jsonify({
            "msg": "Logged in",
            "token": token,
            "uid": user["id"],
            "name": user["name"]
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/up", methods=["POST"])
@need_token
def upload(user):
    """Upload and encrypt file"""
    try:
        if "file" not in request.files:
            return jsonify({"error": "No file"}), 400
        
        file = request.files["file"]
        if file.filename == "":
            return jsonify({"error": "Empty file"}), 400
        
        fid = str(uuid.uuid4())
        old_name = file.filename
        temp_path = os.path.join(Cfg.UP_DIR, f"{fid}_{old_name}")
        
        # Save temp
        file.save(temp_path)
        
        # Encrypt
        enc_path = os.path.join(Cfg.ENC_DIR, f"{fid}.enc")
        enc.enc_file(temp_path, enc_path)
        
        # Get size
        size = os.path.getsize(temp_path)
        
        # Save to db
        db.save_file(fid, old_name, enc_path, size, user["uid"])
        
        # Clean temp
        os.remove(temp_path)
        
        return jsonify({
            "msg": "Uploaded",
            "fid": fid,
            "name": old_name,
            "size": size
        }), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/files", methods=["GET"])
@need_token
def get_files(user):
    """Get user's files"""
    try:
        files = db.get_user_files(user["uid"])
        return jsonify({"files": files}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/dl/<fid>", methods=["GET"])
@need_token
def download(user, fid):
    """Download file"""
    try:
        file_info = db.get_file(fid)
        if not file_info:
            return jsonify({"error": "No file"}), 404
        
        # Check access
        if file_info["owner"] != user["uid"] and not db.has_access(fid, user["uid"]):
            return jsonify({"error": "Access denied"}), 403
        
        # Decrypt
        dec_path = os.path.join(Cfg.UP_DIR, f"dec_{fid}_{file_info['name']}")
        enc.dec_file(file_info["path"], dec_path)
        
        # Send file
        resp = send_file(dec_path, as_attachment=True, download_name=file_info["name"])
        
        # Cleanup after send
        @resp.call_on_close
        def cleanup():
            if os.path.exists(dec_path):
                os.remove(dec_path)
        
        return resp
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/share", methods=["POST"])
@need_token
def share(user):
    """Share file with another user"""
    try:
        data = request.json
        fid = data.get("fid")
        target_name = data.get("target")
        perm = data.get("perm", "read")
        
        # Check file exists and user owns it
        file_info = db.get_file(fid)
        if not file_info or file_info["owner"] != user["uid"]:
            return jsonify({"error": "No access"}), 404
        
        # Find target user
        target = db.get_user(target_name)
        if not target:
            return jsonify({"error": "User not found"}), 404
        
        # Share
        db.share_file(fid, target["id"], perm)
        
        return jsonify({"msg": f"Shared with {target_name}"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/del/<fid>", methods=["DELETE"])
@need_token
def delete(user, fid):
    """Delete file"""
    try:
        file_info = db.get_file(fid)
        if not file_info or file_info["owner"] != user["uid"]:
            return jsonify({"error": "No access"}), 404
        
        # Delete encrypted file
        if os.path.exists(file_info["path"]):
            os.remove(file_info["path"])
        
        # Delete from db
        db.del_file(fid)
        
        return jsonify({"msg": "Deleted"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("Starting server on http://localhost:5000")
    app.run(debug=True, port=5000)