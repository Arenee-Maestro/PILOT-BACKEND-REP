from datetime import datetime

from flask import jsonify, request, g

from .models import Task
from .extensions import db
from .routes import lr_pilot_bp, token_required


@lr_pilot_bp.route("/tasks", methods=["GET"])
@token_required
def list_tasks():
    page_raw = request.args.get("page", "1")
    per_page_raw = request.args.get("per_page", "10")

    try:
        page = int(page_raw)
        per_page = int(per_page_raw)
    except ValueError:
        return jsonify({
            "error": "validation_error",
            "message": "page and per_page must be whole numbers",
        }), 400

    if page < 1 or per_page < 1:
        return jsonify({
            "error": "validation_error",
            "message": "page and per_page must be at least 1",
        }), 400

    if per_page > 50:
        per_page = 50 

    offset = (page - 1) * per_page

    tasks_query = Task.query.filter_by(user_id=g.current_user_id).order_by(Task.id)

    total = tasks_query.count()

    tasks = tasks_query.offset(offset).limit(per_page).all()

    result = []
    for task in tasks:
        result.append({
            "id": task.id,
            "title": task.title,
            "due_at": task.due_at.isoformat(),
            "alert_at": task.alert_at.isoformat(),
            "is_done": task.is_done,
            "details": task.details,
            "user_id": task.user_id,
        })    

    if total == 0:
        pages = 0
    else:
        pages = (total + per_page - 1) // per_page

    return jsonify({
        "tasks": result,
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
    }), 200

@lr_pilot_bp.route("/tasks", methods=["POST"])
@token_required
def create_task():
    data = request.get_json() or {}
    
    title = data.get("title")

    if not title:
        return jsonify({
            "error": "validation_error",
            "message": "title is required",
        }), 400
    
    if not isinstance(title, str):
        return jsonify({
            "error": "validation_error",
            "message": "title must be text",
        }), 400
    
    is_done = data.get("is_done", False)
    
    details = data.get("details")

    now = datetime.utcnow()

    task = Task(
        title=title,
        due_at=now,
        alert_at=now,
        is_done=is_done,
        details=details,
        user_id=g.current_user_id,
    )

    db.session.add(task)
    db.session.commit()
   
    return jsonify({
        "id": task.id,
        "title": task.title,
        "due_at": task.due_at.isoformat(),
        "alert_at": task.alert_at.isoformat(),
        "is_done": task.is_done,
        "details": task.details,
        "user_id": task.user_id,
    }), 201 

@lr_pilot_bp.route("/tasks/<int:id>", methods=["GET"])
@token_required
def find_task(id):
    task = Task.query.get(id)

    if task is None:
        return jsonify({
            "error": "validation_error",
            "message": "task not found"
        }), 404    
    if task.user_id != g.current_user_id:
        return jsonify({
            "error": "validation_error",
            "message": "task not found"
        }), 404
    else:
        return jsonify({
            "id": task.id,
            "title": task.title,
            "due_at": task.due_at.isoformat(),
            "alert_at": task.alert_at.isoformat(),
            "is_done": task.is_done,
            "details": task.details,
            "user_id": task.user_id,
        }), 200
    
@lr_pilot_bp.route("/tasks/<int:id>", methods=["PATCH"])
@token_required
def update_task(id):
    task = Task.query.get(id)

    if task is None:
        return jsonify({
            "error": "validation_error",
            "message": "task not found"
        }), 404
    if task.user_id != g.current_user_id:
        return jsonify({
            "error": "validation_error",
            "message": "task not found"
        }), 404

    data = request.get_json() or {}

    new_title = data.get("title")

    if new_title is not None:
        if not isinstance(new_title, str):
            return jsonify({
                "error": "validation_error",
                "message": "title must be text"
            }), 400
        task.title = new_title

    new_details = data.get("details")    

    if new_details is not None:
        if not isinstance(new_details, str):
            return jsonify({
                "error": "validation_error",
                "message": "details must be text"
            }), 400
        task.details = new_details

    db.session.commit()

    return jsonify({
        "id": task.id,
        "title": task.title,
        "due_at": task.due_at.isoformat(),
        "alert_at": task.alert_at.isoformat(),
        "is_done": task.is_done,
        "details": task.details,
        "user_id": task.user_id,
    }), 200

@lr_pilot_bp.route("/tasks/<int:id>", methods=["DELETE"])
@token_required
def delete_task(id):
    task = Task.query.get(id)

    if task is None:
        return jsonify({
            "error": "validation_error",
            "message": "task not found"
        }), 404
    if task.user_id != g.current_user_id:
        return jsonify({
            "error": "validation_error",
            "message": "task not found"
        }), 404

    db.session.delete(task)
    db.session.commit()

    return "", 204
