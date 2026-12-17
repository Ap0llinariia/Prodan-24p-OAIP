import sqlite3

from flask import Flask, redirect, render_template, request

app = Flask(__name__)


def get_db():
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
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


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        f = request.form
        conn = get_db()
        conn.execute(
            "INSERT INTO applications (name, age, direction, goal) VALUES (?, ?, ?, ?)",
            (f["name"], f["age"], f["direction"], f["goal"]),
        )
        conn.commit()
        conn.close()
        return redirect("/applications")
    return render_template("index.html")


@app.route("/applications")
def show_applications():
    search = request.args.get("search", "").strip()
    direction = request.args.get("direction", "")
    age_filter = request.args.get("age_filter", "")
    sort = request.args.get("sort", "new")

    sql = "SELECT * FROM applications WHERE 1=1"
    params = []

    if search:
        sql += " AND name LIKE ?"
        params.append("%" + search + "%")

    if direction:
        sql += " AND direction = ?"
        params.append(direction)

    if age_filter == "minor":
        sql += " AND age < ?"
        params.append(18)
    elif age_filter == "adult":
        sql += " AND age >= ?"
        params.append(18)

    if sort == "old":
        sql += " ORDER BY id ASC"
    else:
        sql += " ORDER BY id DESC"

    conn = get_db()
    applications = conn.execute(sql, params).fetchall()
    conn.close()

    return render_template(
        "applications.html",
        applications=applications,
        search=search,
        direction=direction,
        age_filter=age_filter,
        sort=sort,
        total=len(applications),
    )


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    conn = get_db()
    if request.method == "POST":
        f = request.form
        conn.execute(
            "UPDATE applications SET name=?, age=?, direction=?, goal=? WHERE id=?",
            (f["name"], f["age"], f["direction"], f["goal"], id),
        )
        conn.commit()
        conn.close()
        return redirect("/applications")
    item = conn.execute("SELECT * FROM applications WHERE id=?", (id,)).fetchone()
    conn.close()
    if item is None:
        return "Заявка не найдена", 404
    return render_template("edit.html", item=item)


@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    conn = get_db()
    conn.execute("DELETE FROM applications WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/applications")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
