from database import execute, query_all, query_one


def create_escalation(conversation_id, user_id, query_text, reason):
    return execute(
        "INSERT INTO escalations (conversation_id, user_id, query_text, reason) "
        "VALUES (%s, %s, %s, %s)",
        (conversation_id, user_id, query_text, reason))


def list_escalations(status=None):
    if status:
        return query_all(
            "SELECT e.*, u.full_name, u.email FROM escalations e "
            "JOIN users u ON u.id = e.user_id WHERE e.status = %s "
            "ORDER BY e.id DESC", (status,))
    return query_all(
        "SELECT e.*, u.full_name, u.email FROM escalations e "
        "JOIN users u ON u.id = e.user_id ORDER BY e.id DESC")


def get_escalation(escalation_id):
    return query_one("SELECT * FROM escalations WHERE id = %s", (escalation_id,))


def update_escalation_status(escalation_id, status):
    resolved = "NOW()" if status == "resolved" else "NULL"
    execute(
        f"UPDATE escalations SET status = %s, resolved_at = {resolved} WHERE id = %s",
        (status, escalation_id))