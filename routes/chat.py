from flask import (Blueprint, g, jsonify, redirect, render_template, request,
                   url_for)

from models.conversation import (close_open_conversations, list_messages,
                                 get_or_create_open_conversation)
from services.chat_service import escalate_conversation, process_message
from utils.decorators import api_login_required, login_required

chat_bp = Blueprint("chat", __name__)


@chat_bp.get("/")
def index():
    if g.get("user"):
        return redirect(url_for("chat.chat_page"))
    return render_template("index.html")


@chat_bp.get("/chat")
@login_required
def chat_page():
    conversation = get_or_create_open_conversation(g.user["id"])
    messages = list_messages(conversation["id"])
    return render_template("chat.html", conversation=conversation, messages=messages)


@chat_bp.post("/api/chat/message")
@api_login_required
def send_message():
    payload = request.get_json(silent=True) or {}
    conversation_id = payload.get("conversation_id")
    text = (payload.get("message") or "").strip()

    if not isinstance(conversation_id, int):
        return jsonify({"error": "A valid conversation id is required."}), 400
    if not text:
        return jsonify({"error": "Message cannot be empty."}), 400
    if len(text) > 1000:
        return jsonify({"error": "Message exceeds the 1000 character limit."}), 400

    try:
        result = process_message(g.user, conversation_id, text)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify(result)


@chat_bp.post("/api/chat/escalate")
@api_login_required
def escalate():
    payload = request.get_json(silent=True) or {}
    conversation_id = payload.get("conversation_id")
    note = (payload.get("note") or "").strip()

    if not isinstance(conversation_id, int):
        return jsonify({"error": "A valid conversation id is required."}), 400

    try:
        result = escalate_conversation(g.user, conversation_id, note)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify(result)


@chat_bp.post("/api/chat/new")
@api_login_required
def new_conversation():
    close_open_conversations(g.user["id"])
    conversation = get_or_create_open_conversation(g.user["id"])
    return jsonify({"conversation_id": conversation["id"]})


@chat_bp.get("/api/chat/history/<int:conversation_id>")
@api_login_required
def history(conversation_id):
    from models.conversation import get_conversation

    conversation = get_conversation(conversation_id)
    if conversation is None or conversation["user_id"] != g.user["id"]:
        return jsonify({"error": "Conversation not found."}), 404
    return jsonify({"messages": list_messages(conversation_id)})