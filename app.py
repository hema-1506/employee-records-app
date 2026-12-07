from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-secret")

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)

@app.route("/")
def index():
    search = request.args.get("search", "").strip()
    query = Employee.query
    if search:
        query = query.filter(Employee.name.ilike(f"%{search}%"))
    employees = query.order_by(Employee.id.desc()).all()
    return render_template("index.html", employees=employees)

@app.route("/add", methods=["GET", "POST"])
def add_employee():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        department = request.form.get("department", "").strip()
        phone = request.form.get("phone", "").strip()

        if not all([name, email, department, phone]):
            flash("All fields are required.", "danger")
        elif Employee.query.filter_by(email=email).first():
            flash("This email already exists.", "danger")
        else:
            db.session.add(Employee(
                name=name, email=email,
                department=department, phone=phone
            ))
            db.session.commit()
            flash("Employee added successfully.", "success")
            return redirect(url_for("index"))

    return render_template("add_employee.html")

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_employee(id):
    employee = db.get_or_404(Employee, id)

    if request.method == "POST":
        employee.name = request.form.get("name", "").strip()
        employee.email = request.form.get("email", "").strip().lower()
        employee.department = request.form.get("department", "").strip()
        employee.phone = request.form.get("phone", "").strip()

        db.session.commit()
        flash("Employee updated successfully.", "success")
        return redirect(url_for("index"))

    return render_template("edit_employee.html", employee=employee)

@app.route("/delete/<int:id>", methods=["POST"])
def delete_employee(id):
    employee = db.get_or_404(Employee, id)
    db.session.delete(employee)
    db.session.commit()
    flash("Employee deleted successfully.", "success")
    return redirect(url_for("index"))

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
