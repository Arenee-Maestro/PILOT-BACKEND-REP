from .models import User
from .extensions import db
from werkzeug.security import generate_password_hash


from flask import Blueprint, jsonify, request

lr_pilot_bp = Blueprint(
    "life_routines",
    __name__,
    url_prefix="/life_routines"
)

@lr_pilot_bp.route("/", methods=["GET"])
def get_routines():
    return "life_routines welcomes you" 

@lr_pilot_bp.route("/health", methods=["GET"])
def get_health():
    return jsonify({"project health status": "ok"}), 200

@lr_pilot_bp.route("/register", methods=["POST"])
def post_register():
    data = request.get_json()

    email = data.get("email") if data else None
    password = data.get("password") if data else None

    if not email:
        return jsonify(
            {"error": "validation_error", "message": "email is required"}
        ), 400

    if not password:
        return jsonify(
            {"error": "validation_error", "message": "password is required"}
        ), 400

    if not all(isinstance(value, str) for value in (email, password)):
        return jsonify(
            {"error": "validation_error", "message": "inputs are invalid"}
        ), 400

    if len(email) > 200:
        return jsonify(
            {"error": "validation_error", "message": "email is too long"}
        ), 400

    if len(password) < 8:
        return jsonify(
            {"error": "validation_error", "message": "password is too short"}
        ), 400

    if len(password) > 100:
        return jsonify(
            {"error": "validation_error", "message": "password is too long"}
        ), 400

    existing_user = User.query.filter_by(email=email).first()

    if existing_user is not None:
        return jsonify(
            {"error": "duplicate_email", "message": "email does exist already"}
        ), 409

    password_hash = generate_password_hash(password, method= "pbkdf2:sha256")

    new_user = User(email=email, password_hash=password_hash)

    db.session.add(new_user)

    db.session.commit()

    return jsonify({
        "id": new_user.id,
        "email": new_user.email,
        "created_at": new_user.created_at.isoformat()
    }), 201
