from database import execute, query_all, query_one


def create_conversation(user_id):
    return execute("INSERT INTO conversations (user_id, status) VALUES (%s, 'open')", (user_id,))


def get_open_conversation(user_id):
    return query_one(
        "SELECT * FROM conversations WHERE user_id = %s AND status IN ('open','escalated') "
        "ORDER BY id DESC LIMIT 1", (user_id,))


def get_or_create_open_conversation(user_id):
    conversation = get_open_conversation(user_id)
    if conversation:
        return conversation
    conversation_id = create_conversation(user_id)
    return get_conversation(conversation_id)


def get_conversation(conversation_id):
    return query_one("SELECT * FROM conversations WHERE id = %s", (conversation_id,))


def set_status(conversation_id, status):
    ended = "NOW()" if status == "closed" else "NULL"
    execute(
        f"UPDATE conversations SET status = %s, ended_at = {ended} WHERE id = %s",
        (status, conversation_id))


def close_open_conversations(user_id):
    execute(
        "UPDATE conversations SET status = 'closed', ended_at = NOW() "
        "WHERE user_id = %s AND status IN ('open','escalated')", (user_id,))


def add_message(conversation_id, sender, content, matched_faq_id=None,
                intent_category=None, confidence=None, is_fallback=0):
    message_id = execute(
        "INSERT INTO messages (conversation_id, sender, content, matched_faq_id, "
        "intent_category, confidence, is_fallback) VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (conversation_id, sender, content, matched_faq_id,
         intent_category, confidence, is_fallback))
    execute("UPDATE conversations SET message_count = message_count + 1 WHERE id = %s",
            (conversation_id,))
    return message_id


def list_messages(conversation_id):
    return query_all(
        "SELECT m.*, f.question AS faq_question FROM messages m "
        "LEFT JOIN faqs f ON f.id = m.matched_faq_id "
        "WHERE m.conversation_id = %s ORDER BY m.id", (conversation_id,))


def list_conversations(status=None, limit=200):
    if status:
        return query_all(
            "SELECT c.*, u.full_name, u.email FROM conversations c "
            "JOIN users u ON u.id = c.user_id WHERE c.status = %s "
            "ORDER BY c.id DESC LIMIT %s", (status, limit))
    return query_all(
        "SELECT c.*, u.full_name, u.email FROM conversations c "
        "JOIN users u ON u.id = c.user_id ORDER BY c.id DESC LIMIT %s", (limit,))