import os
from datetime import date, datetime
from functools import wraps

from flask import Flask, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-this-key")
database_url = os.environ.get("DATABASE_URL", "sqlite:///sms.db")
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql+psycopg://", 1)
elif database_url.startswith("postgresql://"):
    database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)
if os.environ.get("RENDER"):
    if not os.environ.get("DATABASE_URL"):
        raise RuntimeError("DATABASE_URL must point to the production PostgreSQL database.")
    if not os.environ.get("SECRET_KEY") or os.environ.get("SECRET_KEY") == "dev-only-change-this-key":
        raise RuntimeError("Set a unique SECRET_KEY in production.")
    if not os.environ.get("ADMIN_EMAIL") or len(os.environ.get("ADMIN_PASSWORD", "")) < 12:
        raise RuntimeError("Set ADMIN_EMAIL and an ADMIN_PASSWORD of at least 12 characters.")
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
db = SQLAlchemy(app)
csrf = CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "info"


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    roll_number = db.Column(db.String(40), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False)
    course = db.Column(db.String(100), nullable=False)
    semester = db.Column(db.String(30), nullable=False)
    phone = db.Column(db.String(25), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)
    attendance_date = db.Column(db.Date, nullable=False, default=date.today)
    status = db.Column(db.String(12), nullable=False)
    student = db.relationship("Student", backref=db.backref("attendance", lazy=True))
    __table_args__ = (db.UniqueConstraint("student_id", "attendance_date", name="unique_student_attendance"),)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


@app.context_processor
def inject_today():
    return {"today": date.today()}


@app.route("/health")
def health():
    return jsonify(status="ok", service="student-management-system")


@app.route("/")
@login_required
def dashboard():
    total_students = Student.query.count()
    today_present = Attendance.query.filter_by(attendance_date=date.today(), status="Present").count()
    today_marked = Attendance.query.filter_by(attendance_date=date.today()).count()
    recent_students = Student.query.order_by(Student.created_at.desc()).limit(5).all()
    return render_template("dashboard.html", total_students=total_students,
                           today_present=today_present, today_marked=today_marked,
                           recent_students=recent_students)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(request.args.get("next") or url_for("dashboard"))
        flash("Incorrect email or password.", "error")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("You have been signed out.", "success")
    return redirect(url_for("login"))


@app.route("/students")
@roles_required("admin", "teacher")
def students():
    q = request.args.get("q", "").strip()
    query = Student.query
    if q:
        pattern = f"%{q}%"
        query = query.filter(db.or_(Student.name.ilike(pattern),
                                    Student.roll_number.ilike(pattern),
                                    Student.email.ilike(pattern)))
    records = query.order_by(Student.name.asc()).all()
    return render_template("students.html", students=records, q=q)


@app.route("/students/new", methods=["GET", "POST"])
@roles_required("admin")
def student_new():
    if request.method == "POST":
        student = Student(
            roll_number=request.form.get("roll_number", "").strip(),
            name=request.form.get("name", "").strip(),
            email=request.form.get("email", "").strip().lower(),
            course=request.form.get("course", "").strip(),
            semester=request.form.get("semester", "").strip(),
            phone=request.form.get("phone", "").strip()
        )
        if not all([student.roll_number, student.name, student.email, student.course, student.semester]):
            flash("Please complete all required fields.", "error")
        else:
            db.session.add(student)
            try:
                db.session.commit()
                flash("Student record created.", "success")
                return redirect(url_for("students"))
            except Exception:
                db.session.rollback()
                flash("Roll number or email already exists.", "error")
    return render_template("student_form.html", student=None)


@app.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
@roles_required("admin")
def student_edit(student_id):
    student = db.get_or_404(Student, student_id)
    if request.method == "POST":
        student.roll_number = request.form.get("roll_number", "").strip()
        student.name = request.form.get("name", "").strip()
        student.email = request.form.get("email", "").strip().lower()
        student.course = request.form.get("course", "").strip()
        student.semester = request.form.get("semester", "").strip()
        student.phone = request.form.get("phone", "").strip()
        linked_account = User.query.filter_by(student_id=student.id, role="student").first()
        if linked_account:
            linked_account.name = student.name
            linked_account.email = student.email
        try:
            db.session.commit()
            flash("Student record updated.", "success")
            return redirect(url_for("students"))
        except Exception:
            db.session.rollback()
            flash("Could not update: check that roll number and email are unique.", "error")
    return render_template("student_form.html", student=student)


@app.route("/students/<int:student_id>/delete", methods=["POST"])
@roles_required("admin")
def student_delete(student_id):
    student = db.get_or_404(Student, student_id)
    Attendance.query.filter_by(student_id=student.id).delete()
    User.query.filter_by(student_id=student.id).delete()
    db.session.delete(student)
    db.session.commit()
    flash("Student record deleted.", "success")
    return redirect(url_for("students"))


@app.route("/users", methods=["GET", "POST"])
@roles_required("admin")
def users():
    if request.method == "POST":
        role = request.form.get("role", "").strip()
        password = request.form.get("password", "")
        if role not in ("teacher", "student"):
            flash("Only teacher and student accounts can be created here.", "error")
            return redirect(url_for("users"))
        if len(password) < 10:
            flash("Use a password with at least 10 characters.", "error")
            return redirect(url_for("users"))

        if role == "teacher":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            student_id = None
            if not name or not email:
                flash("Enter the teacher's name and email address.", "error")
                return redirect(url_for("users"))
        else:
            student_id_value = request.form.get("student_id", "").strip()
            student = db.session.get(Student, int(student_id_value)) if student_id_value.isdigit() else None
            if not student:
                flash("Select a valid student record.", "error")
                return redirect(url_for("users"))
            if User.query.filter_by(student_id=student.id).first():
                flash("This student already has a login account.", "error")
                return redirect(url_for("users"))
            name, email, student_id = student.name, student.email, student.id

        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "error")
            return redirect(url_for("users"))
        account = User(name=name, email=email, role=role, student_id=student_id)
        account.set_password(password)
        db.session.add(account)
        try:
            db.session.commit()
            flash(f"{role.title()} account created successfully.", "success")
        except Exception:
            db.session.rollback()
            flash("Could not create account. Check the email and linked student.", "error")
        return redirect(url_for("users"))

    accounts = User.query.filter(User.role != "admin").order_by(User.role.asc(), User.name.asc()).all()
    available_students = Student.query.order_by(Student.name.asc()).all()
    linked_student_ids = {u.student_id for u in User.query.filter_by(role="student").all()}
    available_students = [s for s in available_students if s.id not in linked_student_ids]
    return render_template("users.html", accounts=accounts, available_students=available_students)


@app.route("/attendance", methods=["GET", "POST"])
@roles_required("admin", "teacher")
def attendance():
    selected_date = request.args.get("date", date.today().isoformat())
    try:
        day = date.fromisoformat(selected_date)
    except ValueError:
        day = date.today()
    records = Student.query.order_by(Student.name.asc()).all()
    if request.method == "POST":
        day = date.fromisoformat(request.form.get("attendance_date", date.today().isoformat()))
        for student in records:
            status = request.form.get(f"status_{student.id}")
            if status not in ("Present", "Absent", "Late"):
                continue
            entry = Attendance.query.filter_by(student_id=student.id, attendance_date=day).first()
            if entry:
                entry.status = status
            else:
                db.session.add(Attendance(student_id=student.id, attendance_date=day, status=status))
        db.session.commit()
        flash("Attendance saved.", "success")
        return redirect(url_for("attendance", date=day.isoformat()))
    existing = {a.student_id: a.status for a in Attendance.query.filter_by(attendance_date=day).all()}
    return render_template("attendance.html", students=records, selected_date=day, existing=existing)


@app.route("/my-record")
@roles_required("student")
def my_record():
    student = db.session.get(Student, current_user.student_id) if current_user.student_id else None
    if not student:
        abort(404)
    history = Attendance.query.filter_by(student_id=student.id).order_by(Attendance.attendance_date.desc()).limit(30).all()
    return render_template("my_record.html", student=student, history=history)


@app.errorhandler(403)
def forbidden(_error):
    return render_template("error.html", code=403, message="You do not have permission to view this page."), 403


@app.errorhandler(404)
def not_found(_error):
    return render_template("error.html", code=404, message="The page or record could not be found."), 404


def initialize_database():
    with app.app_context():
        db.create_all()
        email = os.environ.get("ADMIN_EMAIL", "").strip().lower()
        password = os.environ.get("ADMIN_PASSWORD", "")
        if email and password and not User.query.filter_by(email=email).first():
            admin = User(name=os.environ.get("ADMIN_NAME", "System Administrator"), email=email, role="admin")
            admin.set_password(password)
            db.session.add(admin)
            db.session.commit()


initialize_database()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
