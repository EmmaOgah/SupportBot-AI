"""Server-side validation rules for registration, login and admin forms."""

import re

NAME_RE = re.compile(r"^[A-Za-z][A-Za-z .'\-]{1,79}$")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
ORDER_CODE_RE = re.compile(r"^[A-Z]{2,5}-\d{4}-\d{4}$")

SPECIAL_CHARACTERS = set("!@#$%^&*()_+-=[]{};':\"\\|,.<>/?~`")

COMMON_PASSWORDS = {
    "password", "password1", "12345678", "qwerty123", "letmein1",
    "admin123", "welcome1", "iloveyou1", "abc12345",
}


def validate_full_name(name: str):
    name = (name or "").strip()
    if not name:
        return None, "Full name is required."
    if not NAME_RE.match(name):
        return None, ("Full name must be 2-80 characters and may contain only "
                      "letters, spaces, apostrophes, hyphens and periods.")
    return re.sub(r"\s+", " ", name), None


def validate_email(email: str):
    email = (email or "").strip().lower()
    if not email:
        return None, "Email address is required."
    if len(email) > 190:
        return None, "Email address is too long."
    if not EMAIL_RE.match(email):
        return None, "Enter a valid email address."
    return email, None


def validate_password(password: str, email: str = "", full_name: str = ""):
    password = password or ""
    errors = []
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long.")
    if len(password) > 64:
        errors.append("Password must be 64 characters or fewer.")
    if not re.search(r"[A-Z]", password):
        errors.append("Password must contain an uppercase letter.")
    if not re.search(r"[a-z]", password):
        errors.append("Password must contain a lowercase letter.")
    if not re.search(r"\d", password):
        errors.append("Password must contain a digit.")
    if not any(character in SPECIAL_CHARACTERS for character in password):
        errors.append("Password must contain a special character.")
    if re.search(r"\s", password):
        errors.append("Password must not contain whitespace.")
    if password.lower() in COMMON_PASSWORDS:
        errors.append("This password is too common.")
    if email and email.split("@")[0].lower() in password.lower():
        errors.append("Password must not contain your email name.")
    if full_name:
        for part in full_name.split():
            if len(part) >= 3 and part.lower() in password.lower():
                errors.append("Password must not contain your name.")
                break
    return password, errors


def validate_registration(form):
    errors = {}
    full_name, name_error = validate_full_name(form.get("full_name"))
    if name_error:
        errors["full_name"] = name_error

    email, email_error = validate_email(form.get("email"))
    if email_error:
        errors["email"] = email_error

    password = form.get("password") or ""
    _, password_errors = validate_password(password, email or "", full_name or "")
    if password_errors:
        errors["password"] = password_errors

    if password != (form.get("confirm_password") or ""):
        errors["confirm_password"] = "Passwords do not match."

    return {"full_name": full_name, "email": email, "password": password}, errors


def validate_login(form):
    errors = {}
    email, email_error = validate_email(form.get("email"))
    if email_error:
        errors["email"] = email_error
    password = form.get("password") or ""
    if not password:
        errors["password"] = "Password is required."
    return {"email": email, "password": password}, errors


def validate_faq_form(form):
    errors = {}
    category = (form.get("category") or "").strip()
    question = (form.get("question") or "").strip()
    answer = (form.get("answer") or "").strip()

    if not 2 <= len(category) <= 80:
        errors["category"] = "Category must be 2-80 characters."
    if not 5 <= len(question) <= 500:
        errors["question"] = "Question must be 5-500 characters."
    if not 5 <= len(answer) <= 5000:
        errors["answer"] = "Answer must be 5-5000 characters."

    return {"category": category, "question": question, "answer": answer}, errors


def validate_order_form(form):
    errors = {}
    order_code = (form.get("order_code") or "").strip().upper()
    customer_email, email_error = validate_email(form.get("customer_email"))
    customer_name = (form.get("customer_name") or "").strip()
    items_summary = (form.get("items_summary") or "").strip()
    status = (form.get("status") or "").strip()

    allowed_statuses = {"processing", "shipped", "out_for_delivery",
                        "delivered", "cancelled"}

    if not ORDER_CODE_RE.match(order_code):
        errors["order_code"] = "Order code must use the format ORD-YYYY-NNNN."
    if email_error:
        errors["customer_email"] = email_error
    if not 2 <= len(customer_name) <= 120:
        errors["customer_name"] = "Customer name must be 2-120 characters."
    if not 3 <= len(items_summary) <= 500:
        errors["items_summary"] = "Items summary must be 3-500 characters."
    if status not in allowed_statuses:
        errors["status"] = "Select a valid order status."

    try:
        total_amount = float(form.get("total_amount"))
        if total_amount <= 0:
            errors["total_amount"] = "Total amount must be greater than zero."
    except (TypeError, ValueError):
        total_amount = None
        errors["total_amount"] = "Total amount must be a number."

    placed_at = (form.get("placed_at") or "").strip()
    if not placed_at:
        errors["placed_at"] = "Placed date is required."

    expected_delivery = (form.get("expected_delivery") or "").strip() or None

    return {
        "order_code": order_code,
        "customer_email": customer_email,
        "customer_name": customer_name,
        "status": status,
        "items_summary": items_summary,
        "total_amount": total_amount,
        "placed_at": placed_at,
        "expected_delivery": expected_delivery,
    }, errors