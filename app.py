import os
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
import firebase_admin
from firebase_admin import credentials, firestore

# =====================================
# APP SETUP
# =====================================
app = Flask(__name__)
CORS(app)

# =====================================
# FIREBASE INITIALIZATION (RENDER SAFE)
# =====================================
firebase_creds = json.loads(os.environ.get("FIREBASE_SERVICE_ACCOUNT"))
cred = credentials.Certificate(firebase_creds)
firebase_admin.initialize_app(cred)

db = firestore.client()

# =====================================
# REGISTER ENDPOINT
# =====================================
@app.route("/register", methods=["POST"])
def register():
    data = request.json

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"status": "error", "message": "Email and password required"}), 400

    users_ref = db.collection("users").where("email", "==", email).limit(1)
    if list(users_ref.stream()):
        return jsonify({"status": "error", "message": "User already exists"}), 409

    db.collection("users").add({
        "email": email,
        "password": password
    })

    return jsonify({"status": "success", "message": "Registered", "email": email}), 201


# =====================================
# LOGIN ENDPOINT
# =====================================
@app.route("/login", methods=["POST"])
def login():
    data = request.json

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"status": "error", "message": "Email and password required"}), 400

    users_ref = db.collection("users") \
        .where("email", "==", email) \
        .where("password", "==", password) \
        .limit(1)

    if not list(users_ref.stream()):
        return jsonify({"status": "error", "message": "Invalid credentials"}), 401

    return jsonify({"status": "success", "message": "Login successful", "email": email}), 200


# =====================================
# GET USERS (OPTIONAL)
# =====================================
@app.route("/users", methods=["GET"])
def get_users():
    users = []
    for doc in db.collection("users").stream():
        data = doc.to_dict()
        data["id"] = doc.id
        users.append(data)

    return jsonify({"status": "success", "users": users}), 200


# =====================================
# HEALTH CHECK
# =====================================
@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "Backend running on Render"}), 200


# =====================================
# RUN SERVER
# =====================================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
