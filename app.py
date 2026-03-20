from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.secret_key = 'your_secret_key'
bcrypt = Bcrypt(app)

# MySQL connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root123",
    database="student_db"
)

# -------- LOGIN ROUTE --------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cursor.fetchone()

        if user and password == user[2]:  # production: use bcrypt check
            session["user"] = username
            return redirect(url_for("home"))
        else:
            return "Invalid credentials"

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

# -------- HOME / DASHBOARD --------
@app.route("/", methods=["GET"])
def home():
    if "user" not in session:
        return redirect(url_for("login"))

    keyword = request.args.get("keyword", "")
    cursor = db.cursor()
    if keyword:
        cursor.execute("SELECT * FROM students WHERE name LIKE %s", ('%' + keyword + '%',))
    else:
        cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()
    return render_template("index.html", students=students, keyword=keyword)

# -------- ADD STUDENT --------
@app.route("/add", methods=["POST"])
def add_student():
    if "user" not in session:
        return redirect(url_for("login"))

    name = request.form["name"]
    grade = request.form["grade"]
    email = request.form["email"]
    phone = request.form["phone"]

    cursor = db.cursor()
    cursor.execute("INSERT INTO students(name, grade, email, phone) VALUES(%s,%s,%s,%s)",
                   (name, grade, email, phone))
    db.commit()
    return redirect(url_for("home"))

# -------- DELETE STUDENT --------
@app.route("/delete/<int:id>")
def delete_student(id):
    if "user" not in session:
        return redirect(url_for("login"))

    cursor = db.cursor()
    cursor.execute("DELETE FROM students WHERE id=%s", (id,))
    db.commit()
    return redirect(url_for("home"))

# -------- EDIT STUDENT --------
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):
    if "user" not in session:
        return redirect(url_for("login"))

    cursor = db.cursor()
    if request.method == "POST":
        name = request.form["name"]
        grade = request.form["grade"]
        email = request.form["email"]
        phone = request.form["phone"]
        cursor.execute("UPDATE students SET name=%s, grade=%s, email=%s, phone=%s WHERE id=%s",
                       (name, grade, email, phone, id))
        db.commit()
        return redirect(url_for("home"))
    else:
        cursor.execute("SELECT * FROM students WHERE id=%s", (id,))
        student = cursor.fetchone()
        if student:
            return render_template("edit.html", student=student)
        else:
            return "Student not found"

if __name__ == "__main__":
    app.run(debug=True)
