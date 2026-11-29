from database import execute, query_all, query_one


def load_knowledge_base():
    """Return active FAQs with their alternative phrasings."""
    faqs = query_all("SELECT * FROM faqs WHERE is_active = 1 ORDER BY id")
    patterns = query_all("SELECT * FROM faq_patterns ORDER BY id")

    grouped = {}
    for pattern in patterns:
        grouped.setdefault(pattern["faq_id"], []).append(pattern["pattern"])

    for faq in faqs:
        faq["patterns"] = grouped.get(faq["id"], [])
    return faqs


def list_faqs():
    return query_all("SELECT * FROM faqs ORDER BY category, id")


def get_faq(faq_id):
    return query_one("SELECT * FROM faqs WHERE id = %s", (faq_id,))


def get_patterns(faq_id):
    return query_all(
        "SELECT * FROM faq_patterns WHERE faq_id = %s ORDER BY id", (faq_id,))


def create_faq(category, question, answer, is_active=True):
    return execute(
        "INSERT INTO faqs (category, question, answer, is_active) VALUES (%s, %s, %s, %s)",
        (category, question, answer, 1 if is_active else 0),
    )


def update_faq(faq_id, category, question, answer, is_active=True):
    execute(
        "UPDATE faqs SET category = %s, question = %s, answer = %s, is_active = %s "
        "WHERE id = %s",
        (category, question, answer, 1 if is_active else 0, faq_id),
    )


def delete_faq(faq_id):
    execute("DELETE FROM faqs WHERE id = %s", (faq_id,))


def add_pattern(faq_id, pattern):
    return execute(
        "INSERT INTO faq_patterns (faq_id, pattern) VALUES (%s, %s)",
        (faq_id, pattern))


def delete_pattern(pattern_id):
    execute("DELETE FROM faq_patterns WHERE id = %s", (pattern_id,))


def list_categories():
    return query_all("SELECT DISTINCT category FROM faqs ORDER BY category")