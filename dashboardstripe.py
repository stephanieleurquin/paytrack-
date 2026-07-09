@app.route("/")
@login_required
def dashboard():
    conn = sqlite3.connect("db.sqlite")
    c = conn.cursor()

    c.execute("SELECT * FROM invoices")
    invoices = c.fetchall()

    conn.close()

    return render_template("dashboard.html", invoices=invoices)