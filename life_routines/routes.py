from flask import Blueprint, jsonify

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
