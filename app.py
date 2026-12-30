import os, sqlite3
from contextlib import closing
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)
DB = os.getenv("DB_PATH", "todo.db")

def run(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        return con.execute(sql, args).fetchall()

run("CREATE TABLE IF NOT EXISTS todo (id INTEGER PRIMARY KEY, title TEXT, done INTEGER DEFAULT 0)")

PAGE = """<!doctype html><meta name="viewport" content="width=device-width">
<title>To-Do</title><h1>To-Do</h1>
<form method="post" action="/add"><input name="title" required maxlength="200"><button>Add</button></form>
<ul>{% for i, title, done in items %}<li>
{% if done %}<s>{{ title }}</s>{% else %}{{ title }}{% endif %}
<form method="post" action="/toggle/{{ i }}" style="display:inline"><button>Done/Undo</button></form>
<form method="post" action="/delete/{{ i }}" style="display:inline"><button>Delete</button></form>
</li>{% endfor %}</ul>"""

@app.get("/")
def index():
    return render_template_string(PAGE, items=run("SELECT id, title, done FROM todo"))

@app.post("/add")
def add():
    title = request.form.get("title", "").strip()
    if title:
        run("INSERT INTO todo (title) VALUES (?)", (title,))
    return redirect("/")

@app.post("/toggle/<int:i>")
def toggle(i):
    run("UPDATE todo SET done = 1 - done WHERE id = ?", (i,))
    return redirect("/")

@app.post("/delete/<int:i>")
def delete(i):
    run("DELETE FROM todo WHERE id = ?", (i,))
    return redirect("/")

if __name__ == "__main__":
    app.run(port=int(os.getenv("PORT", 5000)))
