import os
import secrets

from flask import Flask, render_template, redirect, url_for, flash, send_from_directory
from flask_login import LoginManager, login_user, login_required, logout_user
from flask_wtf.csrf import CSRFProtect, CSRFError
from werkzeug.security import generate_password_hash, check_password_hash

from forms import RegisterForm, LoginForm
from models import db, User
from analysis.runner import run_all, load_saved, OUTPUT_DIR

PROJECT_TITLE = "Relationship Between Steering Angle and Speed in Simulated Autonomous Driving Data"
TOPIC_ID = "AUT-04"

app = Flask(__name__, instance_relative_config=True)

# Secret key comes from an environment variable, not from the source code.
secret = os.environ.get("SECRET_KEY")
if not secret:
    secret = secrets.token_hex(32)
    print("NOTE: SECRET_KEY is not set. Using a temporary key (you will be signed out on restart).")

app.config["SECRET_KEY"] = secret
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(app.instance_path, "app.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
csrf = CSRFProtect(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Please sign in to view that page."
login_manager.login_message_category = "error"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.context_processor
def project_info():
    return {"project_title": PROJECT_TITLE, "topic_id": TOPIC_ID}


# ---------- Public pages ----------

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html")


# ---------- Authentication ----------

@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        if User.query.filter_by(email=email).first():
            flash("That email is already registered.", "error")
            return redirect(url_for("register"))
        user = User(email=email, password=generate_password_hash(form.password.data))
        db.session.add(user)
        db.session.commit()
        flash("Account created. You can sign in now.", "success")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html", form=form)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return render_template("signed_out.html")


# ---------- Protected research pages ----------

@app.route("/dashboard")
@login_required
def dashboard():
    results, info = load_saved()
    return render_template("dashboard.html", r=results, info=info)


@app.route("/run-analysis", methods=["POST"])
@login_required
def run_analysis():
    try:
        run_all()
        flash("Analysis finished. Results, graphs and animations were regenerated.", "success")
    except FileNotFoundError as e:
        flash(f"Data file problem: {e}", "error")
    except (ValueError, KeyError) as e:
        flash(f"The analysis could not finish: {e}", "error")
    return redirect(url_for("dashboard"))


@app.route("/outputs/<path:filename>")
@login_required
def output_file(filename):
    """Graphs and animations are served only to signed-in users."""
    return send_from_directory(OUTPUT_DIR, filename, max_age=0)


# ---------- Error handling ----------

@app.errorhandler(CSRFError)
def csrf_error(e):
    flash("Your session expired. Please try again.", "error")
    return redirect(url_for("login"))


@app.errorhandler(404)
def page_not_found(e):
    return render_template("home.html"), 404


@app.errorhandler(500)
def server_error(e):
    return "<h2>Something went wrong.</h2><p>Please go back and try again.</p>", 500


if __name__ == "__main__":
    os.makedirs(app.instance_path, exist_ok=True)
    with app.app_context():
        db.create_all()
    app.run(debug=True)