"""Conversation analytics and Matplotlib chart rendering."""

import base64
import io
import threading
from datetime import date, timedelta

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from database import query_all, query_one

sns.set_theme(style="whitegrid")
_CHART_LOCK = threading.Lock()


def _to_dataframe(rows, columns):
    return pd.DataFrame(rows, columns=columns)


def get_metrics():
    total_conversations = query_one("SELECT COUNT(*) AS c FROM conversations")["c"]
    total_messages = query_one("SELECT COUNT(*) AS c FROM messages")["c"]
    user_messages = query_one(
        "SELECT COUNT(*) AS c FROM messages WHERE sender = 'user'")["c"]
    fallback_messages = query_one(
        "SELECT COUNT(*) AS c FROM messages WHERE is_fallback = 1")["c"]
    escalated_conversations = query_one(
        "SELECT COUNT(*) AS c FROM conversations WHERE status = 'escalated'")["c"]
    open_conversations = query_one(
        "SELECT COUNT(*) AS c FROM conversations WHERE status = 'open'")["c"]
    open_escalations = query_one(
        "SELECT COUNT(*) AS c FROM escalations WHERE status = 'open'")["c"]
    average_confidence = query_one(
        "SELECT AVG(confidence) AS a FROM messages "
        "WHERE sender = 'bot' AND confidence IS NOT NULL")["a"]
    total_users = query_one("SELECT COUNT(*) AS c FROM users")["c"]

    escalation_rate = (escalated_conversations / total_conversations * 100) if total_conversations else 0.0
    resolution_rate = 100 - escalation_rate if total_conversations else 0.0
    fallback_rate = (fallback_messages / user_messages * 100) if user_messages else 0.0

    return {
        "total_conversations": total_conversations,
        "total_messages": total_messages,
        "user_messages": user_messages,
        "total_users": total_users,
        "open_conversations": open_conversations,
        "open_escalations": open_escalations,
        "escalated_conversations": escalated_conversations,
        "escalation_rate": round(escalation_rate, 2),
        "resolution_rate": round(resolution_rate, 2),
        "fallback_rate": round(fallback_rate, 2),
        "average_confidence": round(float(average_confidence), 4) if average_confidence else 0.0,
    }


def top_faqs(limit=10):
    return query_all(
        "SELECT f.question, f.category, COUNT(*) AS hits FROM messages m "
        "JOIN faqs f ON f.id = m.matched_faq_id "
        "WHERE m.sender = 'bot' AND m.matched_faq_id IS NOT NULL "
        "GROUP BY f.id, f.question, f.category ORDER BY hits DESC LIMIT %s",
        (limit,))


def unanswered_queries(limit=25):
    return query_all(
        "SELECT m.content, m.created_at, m.confidence, c.id AS conversation_id "
        "FROM messages m JOIN conversations c ON c.id = m.conversation_id "
        "WHERE m.is_fallback = 1 ORDER BY m.id DESC LIMIT %s", (limit,))


def category_distribution():
    return query_all(
        "SELECT intent_category AS category, COUNT(*) AS total FROM messages "
        "WHERE intent_category IS NOT NULL "
        "GROUP BY intent_category ORDER BY total DESC")


def daily_conversations(days=14):
    start = date.today() - timedelta(days=days - 1)
    rows = query_all(
        "SELECT DATE(started_at) AS day, COUNT(*) AS total FROM conversations "
        "WHERE DATE(started_at) >= %s GROUP BY DATE(started_at) ORDER BY day",
        (start,))
    frame = _to_dataframe(rows, ["day", "total"])
    index = pd.date_range(start=start, end=date.today(), freq="D").date
    if frame.empty:
        return pd.DataFrame({"day": index, "total": [0] * len(index)})
    frame["day"] = pd.to_datetime(frame["day"]).dt.date
    frame = frame.set_index("day").reindex(index, fill_value=0).reset_index()
    frame.columns = ["day", "total"]
    return frame


def _figure_to_base64(figure):
    buffer = io.BytesIO()
    figure.savefig(buffer, format="png", bbox_inches="tight", dpi=110)
    plt.close(figure)
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode("ascii")


def build_charts():
    charts = {}
    with _CHART_LOCK:
        trend = daily_conversations()
        figure, axis = plt.subplots(figsize=(7, 3.2))
        sns.lineplot(data=trend, x="day", y="total", marker="o", ax=axis, color="#2563eb")
        axis.set_title("Conversations per day (last 14 days)")
        axis.set_xlabel("")
        axis.set_ylabel("Conversations")
        figure.autofmt_xdate()
        charts["trend"] = _figure_to_base64(figure)

        faqs = top_faqs(8)
        figure, axis = plt.subplots(figsize=(7, 3.6))
        if faqs:
            frame = _to_dataframe(faqs, ["question", "category", "hits"])
            frame["label"] = frame["question"].str.slice(0, 40)
            sns.barplot(data=frame, y="label", x="hits", ax=axis, color="#0ea5e9")
            axis.set_title("Most frequently matched FAQs")
        else:
            axis.text(0.5, 0.5, "No matched FAQs recorded yet",
                      ha="center", va="center")
            axis.set_axis_off()
        axis.set_xlabel("Matches")
        axis.set_ylabel("")
        charts["faqs"] = _figure_to_base64(figure)

        categories = category_distribution()
        figure, axis = plt.subplots(figsize=(5.5, 4))
        if categories:
            frame = _to_dataframe(categories, ["category", "total"])
            axis.pie(frame["total"], labels=frame["category"], autopct="%1.1f%%",
                     startangle=140)
            axis.set_title("Detected intent categories")
        else:
            axis.text(0.5, 0.5, "No intents detected yet", ha="center", va="center")
            axis.set_axis_off()
        charts["categories"] = _figure_to_base64(figure)

    return charts