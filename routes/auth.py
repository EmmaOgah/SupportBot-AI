from flask import (Blueprint, flash, g, redirect, render_template, request,
                   session, url_for)

from models.user import (create_user, get_user_by_email, is_locked,
                         register_failed_attempt, register_successful_login,
                         verify_password)
from utils.validators import validate_login, validate_registration

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if g.get("user"):
        return redirect(url_for("chat.chat_page"))

    form_values = {"full_name": "", "email": ""}
    errors = {}

    if request.method == "POST":
        form_values = {
            "full_name": request.form.get("full_name", ""),
            "email": request.form.get("email", ""),
        }
        cleaned, errors = validate_registration(request.form)

        if not errors and get_user_by_email(cleaned["email"]):
            errors["email"] = "An account with this email address already exists."

        if not errors:
            create_user(cleaned["full_name"], cleaned["email"], cleaned["password"])
            flash("Account created successfully. Please sign in.", "success")
            return redirect(url_for("auth.login"))

    return render_template("register.html", errors=errors, values=form_values)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if g.get("user"):
        return redirect(url_for("chat.chat_page"))

    form_values = {"email": ""}
    errors = {}

    if request.method == "POST":
        form_values["email"] = request.form.get("email", "")
        cleaned, errors = validate_login(request.form)

        if not errors:
            user = get_user_by_email(cleaned["email"])
            if user is None:
                errors["form"] = "Invalid email address or password."
            elif not user["is_active"]:
                errors["form"] = "This account has been deactivated."
            elif is_locked(user):
                errors["form"] = ("Too many failed attempts. The account is locked "
                                  "temporarily. Please try again later.")
            elif not verify_password(user, cleaned["password"]):
                register_failed_attempt(user)
                errors["form"] = "Invalid email address or password."
            else:
                register_successful_login(user)
                session.clear()
                session["user_id"] = user["id"]
                session.permanent = True
                next_url = request.args.get("next", "")
                if next_url.startswith("/") and not next_url.startswith("//"):
                    return redirect(next_url)
                if user["role"] == "admin":
                    return redirect(url_for("admin.dashboard"))
                return redirect(url_for("chat.chat_page"))

    return render_template("login.html", errors=errors, values=form_values)


@auth_bp.route("/logout", methods=["POST", "GET"])
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("auth.login"))