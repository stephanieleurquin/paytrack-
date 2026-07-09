from flask import Flask, request, redirect, send_file
import sqlite3
from datetime import datetime
from reportlab.pdfgen import canvas

app = Flask(__name__)

# ================= DB =================

def get_db():
    conn = sqlite3.connect("db.sqlite")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS invoices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client TEXT,
        amount REAL,
        status TEXT DEFAULT 'UNPAID',
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ================= PDF =================

def generate_pdf(inv):
    filename = f"facture_{inv['id']}.pdf"
    c = canvas.Canvas(filename)

    c.setFont("Helvetica-Bold", 20)
    c.drawString(200, 800, "PAYTRACK FACTURE")

    c.setFont("Helvetica", 12)
    c.drawString(100, 750, f"Client: {inv['client']}")
    c.drawString(100, 730, f"Montant: {inv['amount']} €")
    c.drawString(100, 710, f"Statut: {inv['status']}")
    c.drawString(100, 690, f"Date: {inv['created_at']}")

    c.save()
    return filename

# ================= HOME =================

@app.route("/")
def home():

    conn = get_db()
    invoices = conn.execute("SELECT * FROM invoices ORDER BY id DESC").fetchall()
    conn.close()

    html = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>PAYTRACK</title>

<style>
body {
    margin: 0;
    font-family: Arial;
    background: #eef2f7;
    display: flex;
    justify-content: center;
}

.container {
    width: 95%;
    max-width: 1100px;
    margin-top: 40px;
    text-align: center;
}

h1 {
    color: #1e3a8a;
}

.add {
    display: inline-block;
    background: #16a34a;
    color: white;
    padding: 12px 18px;
    border-radius: 10px;
    text-decoration: none;
    margin: 15px 0;
}

table {
    width: 100%;
    background: white;
    border-collapse: collapse;
    border-radius: 12px;
    overflow: hidden;
}

th {
    background: #1e3a8a;
    color: white;
    padding: 12px;
}

td {
    padding: 12px;
    border-bottom: 1px solid #eee;
    text-align: center;
}

a { text-decoration: none; font-weight: bold; }

.pay { color: green; }
.pdf { color: blue; }
.del { color: red; }
.toggle { color: orange; }

</style>
</head>

<body>

<div class="container">

<h1>💳 PAYTRACK</h1>

<a class="add" href="/add">➕ Nouvelle facture</a>

<table>
<tr>
<th>ID</th>
<th>Client</th>
<th>Montant</th>
<th>Statut</th>
<th>Date</th>
<th>Actions</th>
</tr>
"""

    for inv in invoices:

        status = "✔ PAYÉ" if inv["status"] == "PAID" else "❌ NON PAYÉ"

        html += f"""
<tr>
<td>{inv["id"]}</td>
<td>{inv["client"]}</td>
<td>{inv["amount"]} €</td>
<td>{status}</td>
<td>{inv["created_at"]}</td>
<td>
    <a class="toggle" href="/toggle/{inv['id']}">🔁</a>
    <a class="pdf" href="/pdf/{inv['id']}">📄</a>
    <a class="del" href="/delete/{inv['id']}">🗑</a>
</td>
</tr>
"""

    html += """
</table>

</div>
</body>
</html>
"""
    return html

# ================= ADD (DATE OK) =================

@app.route("/add", methods=["GET", "POST"])
def add():

    if request.method == "POST":

        conn = get_db()
        conn.execute("""
            INSERT INTO invoices (client, amount, status, created_at)
            VALUES (?, ?, 'UNPAID', ?)
        """, (
            request.form["client"],
            float(request.form["amount"]),
            request.form["created_at"]
        ))

        conn.commit()
        conn.close()

        return redirect("/")

    return """
    <h2>➕ Nouvelle facture</h2>

    <form method="POST">
        <input name="client" placeholder="Client"><br><br>
        <input name="amount" placeholder="Montant"><br><br>
        <input type="date" name="created_at"><br><br>
        <button>Créer</button>
    </form>

    <a href="/">Retour</a>
    """

# ================= TOGGLE (PAYÉ / NON PAYÉ) =================

@app.route("/toggle/<int:id>")
def toggle(id):

    conn = get_db()
    inv = conn.execute("SELECT status FROM invoices WHERE id=?", (id,)).fetchone()

    new_status = "PAID" if inv["status"] == "UNPAID" else "UNPAID"

    conn.execute("UPDATE invoices SET status=? WHERE id=?", (new_status, id))
    conn.commit()
    conn.close()

    return redirect("/")

# ================= DELETE =================

@app.route("/delete/<int:id>")
def delete(id):

    conn = get_db()
    conn.execute("DELETE FROM invoices WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/")

# ================= PDF =================

@app.route("/pdf/<int:id>")
def pdf(id):

    conn = get_db()
    inv = conn.execute("SELECT * FROM invoices WHERE id=?", (id,)).fetchone()
    conn.close()

    file = generate_pdf(inv)
    return send_file(file, as_attachment=True)

# ================= RUN =================

if __name__ == "__main__":
    print("PAYTRACK READY 🚀")
    app.run(debug=True)