from datetime import datetime

from flask import (Blueprint, flash, g, redirect, render_template, request,
                   url_for)

from chatbot.engine import reload_engine
from models.conversation import get_conversation, list_conversations, list_messages
from models.escalation import list_escalations, update_escalation_status
from models.evaluation import add_sample, delete_sample, list_samples
from models.faq import (add_pattern, create_faq, delete_faq, delete_pattern,
                        get_faq, get_patterns, list_faqs, update_faq)
from models.order import (create_order, delete_order, get_order, list_orders,
                          update_order)
from models.user import fetch_users, set_active, set_role
from services.analytics import (build_charts, get_metrics, top_faqs,
                                unanswered_queries)
from services.evaluation_service import run_evaluation
from utils.decorators import admin_required
from utils.validators import validate_faq_form, validate_order_form

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.get("/")
@admin_required
def dashboard():
    return render_template(
        "admin/dashboard.html",
        metrics=get_metrics(),
        charts=build_charts(),
        top_faqs=top_faqs(10),
        unanswered=unanswered_queries(15),
    )


# ---------------------------------------------------------------- FAQs

@admin_bp.get("/faqs")
@admin_required
def faqs():
    return render_template("admin/faqs.html", faqs=list_faqs())


@admin_bp.route("/faqs/new", methods=["GET", "POST"])
@admin_required
def faq_create():
    errors = {}
    values = {"category": "", "question": "", "answer": "", "is_active": True}

    if request.method == "POST":
        cleaned, errors = validate_faq_form(request.form)
        values = {**cleaned, "is_active": request.form.get("is_active") == "on"}
        if not errors:
            create_faq(cleaned["category"], cleaned["question"], cleaned["answer"],
                       values["is_active"])
            reload_engine()
            flash("FAQ created successfully.", "success")
            return redirect(url_for("admin.faqs"))

    return render_template("admin/faq_form.html", errors=errors, values=values,
                           faq=None, patterns=[])


@admin_bp.route("/faqs/<int:faq_id>/edit", methods=["GET", "POST"])
@admin_required
def faq_edit(faq_id):
    faq = get_faq(faq_id)
    if faq is None:
        flash("FAQ not found.", "error")
        return redirect(url_for("admin.faqs"))

    errors = {}
    values = {"category": faq["category"], "question": faq["question"],
              "answer": faq["answer"], "is_active": bool(faq["is_active"])}

    if request.method == "POST":
        cleaned, errors = validate_faq_form(request.form)
        values = {**cleaned, "is_active": request.form.get("is_active") == "on"}
        if not errors:
            update_faq(faq_id, cleaned["category"], cleaned["question"],
                       cleaned["answer"], values["is_active"])
            reload_engine()
            flash("FAQ updated successfully.", "success")
            return redirect(url_for("admin.faq_edit", faq_id=faq_id))

    return render_template("admin/faq_form.html", errors=errors, values=values,
                           faq=faq, patterns=get_patterns(faq_id))


@admin_bp.post("/faqs/<int:faq_id>/delete")
@admin_required
def faq_delete(faq_id):
    delete_faq(faq_id)
    reload_engine()
    flash("FAQ deleted.", "success")
    return redirect(url_for("admin.faqs"))


@admin_bp.post("/faqs/<int:faq_id>/patterns")
@admin_required
def pattern_create(faq_id):
    pattern = (request.form.get("pattern") or "").strip()
    if not 3 <= len(pattern) <= 500:
        flash("Alternative phrasing must be between 3 and 500 characters.", "error")
    else:
        add_pattern(faq_id, pattern)
        reload_engine()
        flash("Alternative phrasing added.", "success")
    return redirect(url_for("admin.faq_edit", faq_id=faq_id))


@admin_bp.post("/patterns/<int:pattern_id>/delete")
@admin_required
def pattern_delete(pattern_id):
    faq_id = request.form.get("faq_id", type=int)
    delete_pattern(pattern_id)
    reload_engine()
    flash("Alternative phrasing removed.", "success")
    return redirect(url_for("admin.faq_edit", faq_id=faq_id))


# ---------------------------------------------------------------- Orders

@admin_bp.get("/orders")
@admin_required
def orders():
    return render_template("admin/orders.html", orders=list_orders())


@admin_bp.route("/orders/new", methods=["GET", "POST"])
@admin_required
def order_create():
    errors = {}
    values = {"order_code": "", "customer_email": "", "customer_name": "",
              "status": "processing", "items_summary": "", "total_amount": "",
              "placed_at": "", "expected_delivery": ""}

    if request.method == "POST":
        cleaned, errors = validate_order_form(request.form)
        values = {**cleaned, "total_amount": request.form.get("total_amount", ""),
                  "placed_at": request.form.get("placed_at", ""),
                  "expected_delivery": request.form.get("expected_delivery", "")}
        if not errors:
            try:
                create_order(**cleaned)
                flash("Order record created.", "success")
                return redirect(url_for("admin.orders"))
            except Exception:
                errors["order_code"] = "An order with this code already exists."

    return render_template("admin/order_form.html", errors=errors, values=values,
                           order=None)


@admin_bp.route("/orders/<int:order_id>/edit", methods=["GET", "POST"])
@admin_required
def order_edit(order_id):
    order = get_order(order_id)
    if order is None:
        flash("Order not found.", "error")
        return redirect(url_for("admin.orders"))

    errors = {}
    values = {
        "order_code": order["order_code"],
        "customer_email": order["customer_email"],
        "customer_name": order["customer_name"],
        "status": order["status"],
        "items_summary": order["items_summary"],
        "total_amount": str(order["total_amount"]),
        "placed_at": order["placed_at"].strftime("%Y-%m-%dT%H:%M"),
        "expected_delivery": order["expected_delivery"].isoformat()
        if order["expected_delivery"] else "",
    }

    if request.method == "POST":
        cleaned, errors = validate_order_form(request.form)
        values = {**cleaned, "total_amount": request.form.get("total_amount", ""),
                  "placed_at": request.form.get("placed_at", ""),
                  "expected_delivery": request.form.get("expected_delivery", "")}
        if not errors:
            try:
                update_order(order_id, **cleaned)
                flash("Order updated.", "success")
                return redirect(url_for("admin.orders"))
            except Exception:
                errors["order_code"] = "An order with this code already exists."

    return render_template("admin/order_form.html", errors=errors, values=values,
                           order=order)


@admin_bp.post("/orders/<int:order_id>/delete")
@admin_required
def order_delete(order_id):
    delete_order(order_id)
    flash("Order deleted.", "success")
    return redirect(url_for("admin.orders"))


# ---------------------------------------------------------------- Conversations

@admin_bp.get("/conversations")
@admin_required
def conversations():
    status = request.args.get("status")
    if status not in {"open", "escalated", "closed"}:
        status = None
    return render_template("admin/conversations.html",
                           conversations=list_conversations(status), status=status)


@admin_bp.get("/conversations/<int:conversation_id>")
@admin_required
def conversation_detail(conversation_id):
    conversation = get_conversation(conversation_id)
    if conversation is None:
        flash("Conversation not found.", "error")
        return redirect(url_for("admin.conversations"))
    return render_template("admin/conversation_detail.html",
                           conversation=conversation,
                           messages=list_messages(conversation_id))


# ---------------------------------------------------------------- Escalations

@admin_bp.get("/escalations")
@admin_required
def escalations():
    status = request.args.get("status")
    if status not in {"open", "in_progress", "resolved"}:
        status = None
    return render_template("admin/escalations.html",
                           escalations=list_escalations(status), status=status)


@admin_bp.post("/escalations/<int:escalation_id>/status")
@admin_required
def escalation_status(escalation_id):
    status = request.form.get("status")
    if status not in {"open", "in_progress", "resolved"}:
        flash("Invalid escalation status.", "error")
    else:
        update_escalation_status(escalation_id, status)
        flash("Escalation status updated.", "success")
    return redirect(url_for("admin.escalations"))


# ---------------------------------------------------------------- Evaluation

@admin_bp.route("/evaluation", methods=["GET", "POST"])
@admin_required
def evaluation():
    if request.method == "POST":
        query_text = (request.form.get("query_text") or "").strip()
        expected_faq_id = request.form.get("expected_faq_id", type=int)
        if not 3 <= len(query_text) <= 500:
            flash("Evaluation query must be between 3 and 500 characters.", "error")
        elif expected_faq_id is None:
            flash("Select the expected FAQ for this sample.", "error")
        else:
            add_sample(query_text, expected_faq_id)
            flash("Evaluation sample added.", "success")
        return redirect(url_for("admin.evaluation"))

    return render_template("admin/evaluation.html",
                           samples=list_samples(),
                           faqs=list_faqs(),
                           results=run_evaluation())


@admin_bp.post("/evaluation/<int:sample_id>/delete")
@admin_required
def evaluation_delete(sample_id):
    delete_sample(sample_id)
    flash("Evaluation sample removed.", "success")
    return redirect(url_for("admin.evaluation"))


# ---------------------------------------------------------------- Users

@admin_bp.get("/users")
@admin_required
def users():
    return render_template("admin/users.html", users=fetch_users())


@admin_bp.post("/users/<int:user_id>/toggle")
@admin_required
def user_toggle(user_id):
    if user_id == g.user["id"]:
        flash("You cannot deactivate your own account.", "error")
        return redirect(url_for("admin.users"))
    active = request.form.get("active") == "1"
    set_active(user_id, active)
    flash("User status updated.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.post("/users/<int:user_id>/role")
@admin_required
def user_role(user_id):
    role = request.form.get("role")
    if role not in {"customer", "admin"}:
        flash("Invalid role.", "error")
    elif user_id == g.user["id"]:
        flash("You cannot change your own role.", "error")
    else:
        set_role(user_id, role)
        flash("User role updated.", "success")
    return redirect(url_for("admin.users"))