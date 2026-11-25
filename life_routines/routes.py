import jwt

from datetime import datetime, timedelta, timezone

from flask import Blueprint, jsonify, request, current_app, g

from werkzeug.security import generate_password_hash, check_password_hash

from .models import User
from .extensions import db

from functools import wraps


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


@lr_pilot_bp.route("/login", methods=["POST"])
def post_login():
    data = request.get_json()

    email = data.get("email") if data else None
    password = data.get("password") if data else None

    existing_user = User.query.filter_by(email=email).first()

    if existing_user is None:
        return jsonify({"error": "invalid_credentials"}), 401

    is_ok = check_password_hash(existing_user.password_hash, password)

    if is_ok is False:
        return jsonify({"error": "invalid_credentials"}), 401

    secret = current_app.config["JWT_SECRET_KEY"]
    lifetime_minutes = current_app.config["JWT_LIFETIME_MINUTES"]

    now = datetime.now(timezone.utc)
    exp = now + timedelta(minutes=lifetime_minutes)

    payload = {
        "sub": str(existing_user.id),
        "role": "parent",
        "exp": exp,
    }

    token = jwt.encode(payload, secret, algorithm="HS256")

    return jsonify({"token": token}), 200


def token_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        authorization = request.headers.get("Authorization", "")
        parts = authorization.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({"error": "Authentication token required"}), 401

        try:
            payload = jwt.decode(
                parts[1],
                current_app.config["JWT_SECRET_KEY"],
                algorithms=["HS256"],
            )
            user_id = int(payload["sub"])
        except jwt.ExpiredSignatureError:
            return jsonify({
                "error": "token_expired",
                "message": "token has expired"
            }), 401
        except jwt.InvalidTokenError:
            return jsonify({
                "error": "invalid_token",
                "message": "token is invalid"
            }), 401
        except (KeyError, TypeError, ValueError):
            return jsonify({
                "error": "invalid_token",
                "message": "token is invalid"
            }), 401

        g.current_user_id = user_id
        return view(*args, **kwargs)

    return wrapped


@lr_pilot_bp.route("/tkn-check", methods=["GET"])
@token_required
def tkn_check():
    return jsonify({"user.id": g.current_user_id}), 200


@lr_pilot_bp.route("/protected-test", methods=["GET"])
@token_required
def protected_test():
    return jsonify({
        "message": "ok",
        "user_id": g.current_user_id
    }), 200


@lr_pilot_bp.route("/personal", methods=["GET"])
@token_required
def personal():
    user_id = g.current_user_id
    user = User.query.get(user_id)

    if user is None:
        return jsonify({
            "error": "not_found",
            "message": "profile not found"
        }), 404
    
    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat(),
    }), 200


@lr_pilot_bp.route("/personal", methods=["PATCH"])
@token_required
def update_personal():
    user_id = g.current_user_id
    user = User.query.get(user_id)

    if user is None:
        return jsonify({
            "error": "validation_error",
            "message": "user not found"
        }), 404

    data = request.get_json() or {}

    new_email = data.get("email")

    if new_email is not None:
        if not isinstance(new_email, str):
            return jsonify({
                "error": "validation_error",
                "message": "email must be text"
            }), 400
        if len(new_email) > 200:
            return jsonify({
                "error": "validation_error",
                "message": "email is too long"
            }), 400
        
        user.email = new_email

    db.session.commit()

    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat(),
    }), 200


@lr_pilot_bp.route("/admin", methods=["GET"])
@token_required
def admin_only():
    user_id = g.current_user_id
    user = User.query.get(user_id)

    if user is None:
        return jsonify({
            "error": "validation_error",
            "message": "user not found"
        }), 404

    if user.role != "admin":
        return jsonify({
            "error": "authorization_error",
            "message": "user not permitted"
        }), 403    

    return jsonify({"message": "welcome admin"}), 200

