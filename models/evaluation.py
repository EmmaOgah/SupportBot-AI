from database import execute, query_all


def list_samples():
    return query_all(
        "SELECT s.*, f.question AS expected_question, f.category "
        "FROM evaluation_samples s JOIN faqs f ON f.id = s.expected_faq_id "
        "ORDER BY s.id DESC")


def add_sample(query_text, expected_faq_id):
    return execute(
        "INSERT INTO evaluation_samples (query_text, expected_faq_id) VALUES (%s, %s)",
        (query_text, expected_faq_id))


def delete_sample(sample_id):
    execute("DELETE FROM evaluation_samples WHERE id = %s", (sample_id,))