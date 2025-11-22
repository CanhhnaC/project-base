from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from database import engine, SessionLocal, Base
from models import User

app = Flask(__name__)
app.secret_key = "your-secret-key-change-this"

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# Create tables
Base.metadata.create_all(bind=engine)


@login_manager.user_loader
def load_user(user_id):
    db = SessionLocal()
    user = db.query(User).get(int(user_id))
    db.close()
    return user


@app.route("/")
def index():
    db = SessionLocal()
    user_count = db.query(User).count()
    recent_users = db.query(User).order_by(User.created_at.desc()).limit(5).all()
    db.close()
    return render_template("index.html", user_count=user_count, recent_users=recent_users)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        remember = request.form.get("remember")
        
        db = SessionLocal()
        user = db.query(User).filter(User.username == username).first()
        db.close()
        
        if user is None or not user.check_password(password):
            flash("Invalid username or password", "error")
            return redirect(url_for("login"))
        
        login_user(user, remember=remember)
        flash(f"Welcome back, {user.username}!", "success")
        return redirect(url_for("index"))
    
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        
        if not username or not password:
            flash("All fields are required!", "error")
            return redirect(url_for("register"))
        
        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return redirect(url_for("register"))
        
        if len(password) < 6:
            flash("Password must be at least 6 characters long!", "error")
            return redirect(url_for("register"))
        
        db = SessionLocal()
        existing_user = db.query(User).filter(User.username == username).first()
        
        if existing_user:
            db.close()
            flash("Username already registered!", "error")
            return redirect(url_for("register"))
        
        try:
            user = User(username=username)
            user.set_password(password)
            db.add(user)
            db.commit()
            db.refresh(user)
            db.close()
            
            flash(f"Account created successfully! Please login.", "success")
            return redirect(url_for("login"))
        except Exception as e:
            db.rollback()
            db.close()
            flash(f"Error creating account: {str(e)}", "error")
            return redirect(url_for("register"))
    
    return render_template("register.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@app.route("/users", methods=["GET"])
@login_required
def users():
    db = SessionLocal()
    users_list = db.query(User).all()
    db.close()
    return render_template("users.html", users=users_list)


@app.route("/users/create", methods=["GET", "POST"])
@login_required
def create_user():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        
        if not name or not email:
            flash("Name and email are required!", "error")
            return redirect(url_for("create_user"))
        
        db = SessionLocal()
        try:
            user = User(name=name, email=email)
            db.add(user)
            db.commit()
            flash(f"User {name} created successfully!", "success")
            return redirect(url_for("users"))
        except Exception as e:
            db.rollback()
            flash(f"Error creating user: {str(e)}", "error")
            return redirect(url_for("create_user"))
        finally:
            db.close()
    
    return render_template("create_user.html")


@app.route("/profile")
@login_required
def profile():
    return render_template("profile.html", user=current_user)


def main():
    print("Starting Flask app with authentication...")
    app.run(debug=True, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
