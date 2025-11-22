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
            flash("Tên đăng nhập hoặc mật khẩu không chính xác", "error")
            return redirect(url_for("login"))
        
        login_user(user, remember=remember)
        flash(f"Chào mừng trở lại, {user.username}!", "success")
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
            flash("Tất cả các trường bắt buộc phải được điền!", "error")
            return redirect(url_for("register"))
        
        if password != confirm_password:
            flash("Mật khẩu không khớp!", "error")
            return redirect(url_for("register"))
        
        if len(password) < 6:
            flash("Mật khẩu phải dài ít nhất 6 ký tự!", "error")
            return redirect(url_for("register"))
        
        db = SessionLocal()
        existing_user = db.query(User).filter(User.username == username).first()
        
        if existing_user:
            db.close()
            flash("Tên đăng nhập đã được đăng ký!", "error")
            return redirect(url_for("register"))
        
        try:
            user = User(username=username)
            user.set_password(password)
            db.add(user)
            db.commit()
            db.refresh(user)
            db.close()
            
            flash(f"Tài khoản được tạo thành công! Vui lòng đăng nhập.", "success")
            return redirect(url_for("login"))
        except Exception as e:
            db.rollback()
            db.close()
            flash(f"Lỗi tạo tài khoản: {str(e)}", "error")
            return redirect(url_for("register"))
    
    return render_template("register.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Bạn đã đăng xuất.", "info")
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
        username = request.form.get("username")
        password = request.form.get("password")
        
        if not username or not password:
            flash("Tên đăng nhập và mật khẩu là bắt buộc!", "error")
            return redirect(url_for("create_user"))
        
        if len(password) < 6:
            flash("Mật khẩu phải dài ít nhất 6 ký tự!", "error")
            return redirect(url_for("create_user"))
        
        db = SessionLocal()
        try:
            # Check if username already exists
            existing_user = db.query(User).filter(User.username == username).first()
            if existing_user:
                db.close()
                flash("Tên đăng nhập đã tồn tại!", "error")
                return redirect(url_for("create_user"))
            
            user = User(username=username)
            user.set_password(password)
            db.add(user)
            db.commit()
            flash(f"Người dùng {username} được tạo thành công!", "success")
            return redirect(url_for("users"))
        except Exception as e:
            db.rollback()
            flash(f"Lỗi tạo người dùng: {str(e)}", "error")
            return redirect(url_for("create_user"))
        finally:
            db.close()
    
    return render_template("create_user.html")


@app.route("/profile")
@login_required
def profile():
    return render_template("profile.html", user=current_user)


@app.route("/users/<int:user_id>", methods=["GET"])
@login_required
def view_user(user_id):
    db = SessionLocal()
    user = db.query(User).get(user_id)
    db.close()
    
    if not user:
        flash("Không tìm thấy người dùng!", "error")
        return redirect(url_for("users"))
    
    return render_template("view_user.html", user=user)


@app.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
def edit_user(user_id):
    db = SessionLocal()
    user = db.query(User).get(user_id)
    db.close()
    
    if not user:
        flash("Không tìm thấy người dùng!", "error")
        return redirect(url_for("users"))
    
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        
        if not username:
            flash("Tên đăng nhập là bắt buộc!", "error")
            return redirect(url_for("edit_user", user_id=user_id))
        
        # Check if new username already exists (and it's different from current)
        if username != user.username:
            db = SessionLocal()
            existing_user = db.query(User).filter(User.username == username).first()
            db.close()
            if existing_user:
                flash("Tên đăng nhập đã tồn tại!", "error")
                return redirect(url_for("edit_user", user_id=user_id))
        
        # Only update password if provided
        if password:
            if len(password) < 6:
                flash("Mật khẩu phải dài ít nhất 6 ký tự!", "error")
                return redirect(url_for("edit_user", user_id=user_id))
            
            if password != confirm_password:
                flash("Mật khẩu không khớp!", "error")
                return redirect(url_for("edit_user", user_id=user_id))
        
        db = SessionLocal()
        try:
            user = db.query(User).get(user_id)
            user.username = username
            if password:
                user.set_password(password)
            db.commit()
            flash("Người dùng được cập nhật thành công!", "success")
            return redirect(url_for("view_user", user_id=user_id))
        except Exception as e:
            db.rollback()
            flash(f"Lỗi cập nhật người dùng: {str(e)}", "error")
            return redirect(url_for("edit_user", user_id=user_id))
        finally:
            db.close()
    
    return render_template("edit_user.html", user=user)


@app.route("/users/<int:user_id>/delete", methods=["GET"])
@login_required
def delete_user(user_id):
    db = SessionLocal()
    user = db.query(User).get(user_id)
    
    if not user:
        db.close()
        flash("Không tìm thấy người dùng!", "error")
        return redirect(url_for("users"))
    
    # Prevent deleting current user
    if user.id == current_user.id:
        db.close()
        flash("Bạn không thể xóa tài khoản của chính mình!", "error")
        return redirect(url_for("view_user", user_id=user_id))
    
    try:
        db.delete(user)
        db.commit()
        flash(f"Người dùng {user.username} được xóa thành công!", "success")
    except Exception as e:
        db.rollback()
        flash(f"Lỗi xóa người dùng: {str(e)}", "error")
    finally:
        db.close()
    
    return redirect(url_for("users"))


def main():
    print("Đang khởi động ứng dụng Flask với xác thực...")
    app.run(debug=True, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
