import sqlite3

from flask import Flask, render_template, request

app = Flask(__name__)


def init_db():
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            direction TEXT NOT NULL,
            goal TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/result", methods=["POST"])
def result():
    name = request.form.get("name", "").strip()
    age = request.form.get("age", "").strip()
    direction = request.form.get("direction", "").strip()
    goal = request.form.get("goal", "").strip()

    # Проверка данных
    if not name or not age or not direction or not goal:
        return render_template("index.html", error="Заполните все поля")

    if not age.isdecimal() or not 7 <= int(age) <= 100:
        return render_template("index.html", error="Возраст должен быть числом от 7 до 100")

    age = int(age)

    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO applications (name, age, direction, goal) VALUES (?, ?, ?, ?)",
        (name, age, direction, goal)
    )
    conn.commit()
    conn.close()

    return render_template("result.html", name=name)


@app.route("/applications")
def show_applications():
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM applications ORDER BY id DESC")
    applications = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM applications")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(age) FROM applications")
    average = cursor.fetchone()[0]
    conn.close()

    # Если заявок нет, AVG возвращает None
    average_age = round(average) if average is not None else None

    return render_template(
        "applications.html",
        applications=applications,
        total=total,
        average_age=average_age
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
