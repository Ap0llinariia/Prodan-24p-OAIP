import sqlite3

from flask import Flask, render_template, request, redirect, flash

app = Flask(__name__)
app.secret_key = "change-this-key"

DB_NAME = "applications.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            direction TEXT,
            goal TEXT
        )
        """
    )
    conn.commit()
    conn.close()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/submit", methods=["POST"])
def submit():
    name = request.form["name"]
    age = request.form["age"]
    direction = request.form["direction"]
    goal = request.form["goal"]

    conn = get_connection()
    conn.execute(
        "INSERT INTO applications (name, age, direction, goal) VALUES (?, ?, ?, ?)",
        (name, age, direction, goal),
    )
    conn.commit()
    conn.close()
    return render_template("result.html", name=name, direction=direction)


@app.route("/applications")
def show_applications():
    conn = get_connection()
    applications = conn.execute("SELECT * FROM applications").fetchall()
    conn.close()

    total = len(applications)

    return render_template(
        "applications.html",
        applications=applications,
        total=total,
    )


@app.route("/delete/<int:application_id>", methods=["POST"])
def delete_application(application_id):
    conn = get_connection()
    conn.execute("DELETE FROM applications WHERE id = ?", (application_id,))
    conn.commit()
    conn.close()

    flash("Заявка успешно удалена!")
    return redirect("/applications")


init_db()

if __name__ == "__main__":
    app.run(debug=True)
