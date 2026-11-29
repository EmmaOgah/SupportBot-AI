"""Conversation orchestration: order lookup, NLP matching, escalation."""

import re

from chatbot.engine import detect_order_code, get_engine, is_human_request
from models.conversation import add_message, get_conversation, set_status
from models.escalation import create_escalation
from models.order import get_order_by_code

TRACKING_HINT = re.compile(
    r"\b(track|tracking|order status|status of my order|where is my order|"
    r"delivery status|package status)\b",
    re.IGNORECASE,
)

STATUS_LABELS = {
    "processing": "Processing",
    "shipped": "Shipped",
    "out_for_delivery": "Out for delivery",
    "delivered": "Delivered",
    "cancelled": "Cancelled",
}

FALLBACK_TEXT = (
    "I could not find a confident answer to that question. "
    "You can rephrase it, or select \"Talk to a human\" and a support agent "
    "will follow up with you."
)


def _format_order(order):
    lines = [
        f"Order {order['order_code']}",
        f"Status: {STATUS_LABELS.get(order['status'], order['status'])}",
        f"Items: {order['items_summary']}",
        f"Total: {order['total_amount']}",
        f"Placed on: {order['placed_at']:%d %b %Y}",
    ]
    if order["expected_delivery"]:
        lines.append(f"Expected delivery: {order['expected_delivery']:%d %b %Y}")
    return "\n".join(lines)


def _bot_reply(conversation_id, content, matched_faq_id=None,
               intent_category=None, confidence=None, is_fallback=0):
    message_id = add_message(
        conversation_id, "bot", content, matched_faq_id=matched_faq_id,
        intent_category=intent_category, confidence=confidence,
        is_fallback=is_fallback,
    )
    return {
        "id": message_id,
        "sender": "bot",
        "content": content,
        "intent_category": intent_category,
        "confidence": confidence,
        "is_fallback": bool(is_fallback),
    }


def process_message(user, conversation_id, raw_text):
    conversation = get_conversation(conversation_id)
    if conversation is None or conversation["user_id"] != user["id"]:
        raise ValueError("Conversation not found.")
    if conversation["status"] == "closed":
        raise ValueError("This conversation is closed. Start a new conversation.")

    text = (raw_text or "").strip()
    if not text:
        raise ValueError("Message cannot be empty.")

    add_message(conversation_id, "user", text)

    # 1. Direct order lookup.
    order_code = detect_order_code(text)
    if order_code:
        order = get_order_by_code(order_code)
        if order is None or order["customer_email"].lower() != user["email"].lower():
            reply = _bot_reply(
                conversation_id,
                f"I could not find an order with code {order_code} linked to your account. "
                "Please check the code in your confirmation email.",
                intent_category="order_tracking",
                confidence=1.0,
            )
        else:
            reply = _bot_reply(
                conversation_id, _format_order(order),
                intent_category="order_tracking", confidence=1.0,
            )
        return {"reply": reply, "conversation_id": conversation_id}

    # 2. Tracking intent without an order code.
    if TRACKING_HINT.search(text):
        reply = _bot_reply(
            conversation_id,
            "To check your order status, send your order code in the format "
            "ORD-YYYY-NNNN (for example ORD-2024-0001). You can find it in your "
            "confirmation email.",
            intent_category="order_tracking", confidence=1.0,
        )
        return {"reply": reply, "conversation_id": conversation_id}

    # 3. Explicit human hand-off request.
    if is_human_request(text):
        create_escalation(
            conversation_id, user["id"], text,
            "Customer requested a human agent.")
        set_status(conversation_id, "escalated")
        reply = _bot_reply(
            conversation_id,
            "I have logged your request for a human agent. A support representative "
            "will respond during business hours (Mon-Fri 9:00-18:00, Sat 10:00-14:00).",
            intent_category="escalation", confidence=1.0,
        )
        return {"reply": reply, "conversation_id": conversation_id, "escalated": True}

    # 4. NLP intent matching.
    result = get_engine().match(text)
    if result.matched:
        reply = _bot_reply(
            conversation_id, result.answer,
            matched_faq_id=result.faq_id,
            intent_category=result.category,
            confidence=result.confidence,
        )
        return {"reply": reply, "conversation_id": conversation_id}

    # 5. Fallback.
    reply = _bot_reply(
        conversation_id, FALLBACK_TEXT,
        confidence=result.confidence, is_fallback=1,
    )
    return {
        "reply": reply,
        "conversation_id": conversation_id,
        "fallback": True,
        "alternatives": result.alternatives,
    }


def escalate_conversation(user, conversation_id, note=""):
    conversation = get_conversation(conversation_id)
    if conversation is None or conversation["user_id"] != user["id"]:
        raise ValueError("Conversation not found.")

    query_text = note.strip() or "Customer requested human assistance from the chat window."
    create_escalation(conversation_id, user["id"], query_text,
                      "Manual escalation requested by customer.")
    set_status(conversation_id, "escalated")
    reply = _bot_reply(
        conversation_id,
        "Your request has been forwarded to the support team. "
        "An agent will contact you by email during business hours.",
        intent_category="escalation", confidence=1.0,
    )
    return {"reply": reply, "conversation_id": conversation_id, "escalated": True}