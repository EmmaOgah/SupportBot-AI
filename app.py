import secrets

import click
from flask import (Flask, abort, g, jsonify, render_template, request, session)

from chatbot.engine import ChatbotEngine
from config import Config
from database import close_db
from routes.admin import admin_bp
from routes.auth import auth_bp
from routes.chat import chat_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    app.register_blueprint(auth_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(admin_bp)

    app.teardown_appcontext(close_db)

    @app.context_processor
    def inject_globals():
        def csrf_token():
            token = session.get("csrf_token")
            if not token:
                token = secrets.token_urlsafe(32)
                session["csrf_token"] = token
            return token

        return {"csrf_token": csrf_token, "current_user": g.get("user")}

    @app.before_request
    def load_logged_in_user():
        from models.user import get_user_by_id

        user_id = session.get("user_id")
        g.user = get_user_by_id(user_id) if user_id else None
        if g.user and not g.user["is_active"]:
            session.clear()
            g.user = None

    @app.before_request
    def csrf_protect():
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            token = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token")
            if not token or token != session.get("csrf_token"):
                if request.path.startswith("/api/"):
                    return jsonify({"error": "Invalid or missing CSRF token."}), 400
                abort(400)

    @app.errorhandler(400)
    def bad_request(error):
        return render_template("error.html", code=400,
                               message="Bad request or expired form token."), 400

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("error.html", code=403,
                               message="You do not have permission to view this page."), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html", code=404,
                               message="The page you requested could not be found."), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template("error.html", code=500,
                               message="An unexpected server error occurred."), 500

    register_cli(app)

    with app.app_context():
        try:
            app.extensions["chatbot_engine"] = ChatbotEngine.from_database(
                app.config["CONFIDENCE_THRESHOLD"])
        except Exception as error:
            raise RuntimeError(
                "Unable to initialise the chatbot engine. Verify that MySQL is "
                "running and that db/schema.sql has been imported into the "
                f"'{app.config['DB_NAME']}' database. Original error: {error}"
            ) from error

    return app


def register_cli(app):
    @app.cli.command("create-admin")
    @click.option("--full-name", prompt=True)
    @click.option("--email", prompt=True)
    @click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
    def create_admin(full_name, email, password):
        """Create an administrator account with validated credentials."""
        from models.user import create_user, get_user_by_email
        from utils.validators import validate_email, validate_full_name, validate_password

        name, name_error = validate_full_name(full_name)
        mail, mail_error = validate_email(email)
        _, password_errors = validate_password(password, mail or "", name or "")

        problems = [error for error in (name_error, mail_error) if error] + password_errors
        if problems:
            for problem in problems:
                click.echo(f" - {problem}")
            raise click.Abort()

        if get_user_by_email(mail):
            click.echo("An account with this email already exists.")
            raise click.Abort()

        create_user(name, mail, password, role="admin")
        click.echo(f"Administrator account created for {mail}.")


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)