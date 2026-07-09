from reportlab.pdfgen import canvas
from flask import send_file

@app.route("/pdf/<int:id>")
@login_required
def pdf(id):
    conn = sqlite3.connect("db.sqlite")
    c = conn.cursor()

    c.execute("SELECT * FROM invoices WHERE id=?", (id,))
    inv = c.fetchone()
    conn.close()

    file = f"invoice_{id}.pdf"
    p = canvas.Canvas(file)

    p.drawString(100, 750, f"Invoice #{inv[0]}")
    p.drawString(100, 730, f"Client: {inv[1]}")
    p.drawString(100, 710, f"Email: {inv[2]}")
    p.drawString(100, 690, f"Amount: {inv[4]}€")
    p.drawString(100, 670, f"Status: {inv[6]}")
    p.save()

    return send_file(file, as_attachment=True)