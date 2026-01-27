import os
import mysql.connector
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

def get_db():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "mysql"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", "rootpass"),
        database=os.getenv("MYSQL_DB", "usersdb")
    )

def init_db():
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL
        )
    """)
    db.commit()
    cur.close()
    db.close()

init_db()

# Root page with HTML form
HTML_PAGE = """
<!doctype html>
<html>
<head>
    <title>User App</title>
</head>
<body>
    <h2>Add a User</h2>
    <form id="userForm">
        Name: <input type="text" id="name" required>
        <button type="submit">Add User</button>
    </form>
    <h2>Users List</h2>
    <ul id="users"></ul>

<script>
async function fetchUsers() {
    const res = await fetch('/users');
    const data = await res.json();
    const ul = document.getElementById('users');
    ul.innerHTML = '';
    data.forEach(u => {
        const li = document.createElement('li');
        li.textContent = `${u.id}: ${u.name}`;
        ul.appendChild(li);
    });
}

document.getElementById('userForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('name').value;
    await fetch('/add_user', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({name})
    });
    document.getElementById('name').value = '';
    fetchUsers();
});

fetchUsers();
</script>
</body>
</html>
"""

@app.route("/", methods=["GET"])
def index():
    return render_template_string(HTML_PAGE)

@app.route("/users", methods=["GET"])
def list_users():
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT id, name FROM users")
    users = [{"id": row[0], "name": row[1]} for row in cur.fetchall()]
    cur.close()
    db.close()
    return jsonify(users)

@app.route("/add_user", methods=["POST"])
def add_user():
    data = request.get_json()
    name = data.get("name")
    if not name:
        return jsonify({"error": "Name is required"}), 400

    db = get_db()
    cur = db.cursor()
    cur.execute("INSERT INTO users (name) VALUES (%s)", (name,))
    db.commit()
    cur.close()
    db.close()

    return jsonify({"message": f"User '{name}' stored successfully!"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)

