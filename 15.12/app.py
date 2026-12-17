import sqlite3

from flask import Flask, flash, redirect, render_template, request

app = Flask(__name__)
app.secret_key = "change-me-in-real-project"  # нужен для flash()

DB_NAME = "applications.db"
DIRECTIONS = ["Python", "Web-разработка", "Тестирование"]


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute(
        """CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            direction TEXT NOT NULL,
            goal TEXT NOT NULL
        )"""
    )
    conn.commit()
    conn.close()


def validate(name, age, direction, goal):
    """Возвращает список ошибок (пустой, если всё верно)."""
    errors = []
    if not name:
        errors.append("Имя не должно быть пустым.")
    try:
        age_value = int(age)
        if not 14 <= age_value <= 100:
            errors.append("Возраст должен быть от 14 до 100 лет.")
    except (TypeError, ValueError):
        errors.append("Возраст должен быть целым числом.")
    if direction not in DIRECTIONS:
        errors.append("Выберите направление из списка.")
    if len(goal) < 5:
        errors.append("Цель должна содержать не менее 5 символов.")
    return errors


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form["username"].strip()
        age = request.form["age"]
        direction = request.form["direction"]
        goal = request.form["goal"].strip()

        errors = validate(name, age, direction, goal)
        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("index.html", directions=DIRECTIONS)

        conn = get_connection()
        conn.execute(
            "INSERT INTO applications (name, age, direction, goal) VALUES (?, ?, ?, ?)",
            (name, int(age), direction, goal),
        )
        conn.commit()
        conn.close()
        flash("Заявка отправлена!", "success")
        return redirect("/applications")
    return render_template("index.html", directions=DIRECTIONS)


@app.route("/applications")
def applications():
    conn = get_connection()
    items = conn.execute("SELECT * FROM applications ORDER BY id").fetchall()
    conn.close()
    return render_template("applications.html", applications=items)


@app.route("/delete/<int:application_id>", methods=["POST"])
def delete_application(application_id):
    conn = get_connection()
    conn.execute("DELETE FROM applications WHERE id = ?", (application_id,))
    conn.commit()
    conn.close()
    flash("Заявка удалена.", "success")
    return redirect("/applications")


@app.route("/edit/<int:application_id>", methods=["GET", "POST"])
def edit_application(application_id):
    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form["username"].strip()
        age = request.form["age"]
        direction = request.form["direction"]
        goal = request.form["goal"].strip()

        errors = validate(name, age, direction, goal)
        if errors:
            conn.close()
            for e in errors:
                flash(e, "error")
            # показываем форму снова с тем, что ввёл пользователь
            application = {"id": application_id, "name": name, "age": age,
                           "direction": direction, "goal": goal}
            return render_template("edit.html", application=application,
                                   directions=DIRECTIONS)

        cursor.execute(
            """UPDATE applications
               SET name = ?, age = ?, direction = ?, goal = ?
               WHERE id = ?""",
            (name, int(age), direction, goal, application_id),
        )
        conn.commit()
        conn.close()
        flash("Изменения сохранены.", "success")
        return redirect("/applications")

    cursor.execute("SELECT * FROM applications WHERE id = ?", (application_id,))
    application = cursor.fetchone()
    conn.close()

    if application is None:
        return "Заявка не найдена", 404

    return render_template("edit.html", application=application,
                           directions=DIRECTIONS)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
