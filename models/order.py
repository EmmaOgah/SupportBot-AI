from database import execute, query_all, query_one


def get_order_by_code(order_code):
    return query_one("SELECT * FROM orders WHERE order_code = %s", (order_code,))


def get_order(order_id):
    return query_one("SELECT * FROM orders WHERE id = %s", (order_id,))


def list_orders():
    return query_all("SELECT * FROM orders ORDER BY id DESC")


def create_order(order_code, customer_email, customer_name, status,
                 items_summary, total_amount, placed_at, expected_delivery):
    return execute(
        "INSERT INTO orders (order_code, customer_email, customer_name, status, "
        "items_summary, total_amount, placed_at, expected_delivery) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        (order_code, customer_email, customer_name, status, items_summary,
         total_amount, placed_at, expected_delivery))


def update_order(order_id, order_code, customer_email, customer_name, status,
                 items_summary, total_amount, placed_at, expected_delivery):
    execute(
        "UPDATE orders SET order_code = %s, customer_email = %s, customer_name = %s, "
        "status = %s, items_summary = %s, total_amount = %s, placed_at = %s, "
        "expected_delivery = %s WHERE id = %s",
        (order_code, customer_email, customer_name, status, items_summary,
         total_amount, placed_at, expected_delivery, order_id))


def delete_order(order_id):
    execute("DELETE FROM orders WHERE id = %s", (order_id,))