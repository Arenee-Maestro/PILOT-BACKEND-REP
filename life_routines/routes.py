from flask import Blueprint

lr_pilot_bp = Blueprint(
    "life_routines",
    __name__,
    url_prefix="/life_routines"
)

@lr_pilot_bp.route("/", methods=["GET"])
def get_routines():
    return "life_routines welcomes you" 
