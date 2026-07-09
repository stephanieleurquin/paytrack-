import streamlit as st
import sqlite3
import os
from datetime import date
from reportlab.pdfgen import canvas


# ================= CONFIG =================

st.set_page_config(
    page_title="PAYTRACK",
    page_icon="💳",
    layout="wide"
)


DB = "paytrack.db"
PDF_FOLDER = "pdf"

os.makedirs(PDF_FOLDER, exist_ok=True)


# ================= DATABASE =================


def get_db():

    conn = sqlite3.connect(DB)

    conn.row_factory = sqlite3.Row

    return conn



def init_db():

    conn = get_db()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS invoices (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        client TEXT NOT NULL,

        amount REAL NOT NULL,

        status TEXT DEFAULT 'UNPAID',

        created_at TEXT

    )
    """)

    conn.commit()

    conn.close()


init_db()



# ================= PDF =================


def generate_pdf(invoice):

    filename = f"{PDF_FOLDER}/facture_{invoice['id']}.pdf"


    pdf = canvas.Canvas(filename)


    pdf.setFont(
        "Helvetica-Bold",
        20
    )

    pdf.drawString(
        200,
        800,
        "PAYTRACK FACTURE"
    )


    pdf.setFont(
        "Helvetica",
        12
    )


    pdf.drawString(
        100,
        750,
        f"Client : {invoice['client']}"
    )


    pdf.drawString(
        100,
        720,
        f"Montant : {invoice['amount']} €"
    )


    pdf.drawString(
        100,
        690,
        f"Statut : {invoice['status']}"
    )


    pdf.drawString(
        100,
        660,
        f"Date : {invoice['created_at']}"
    )


    pdf.save()


    return filename



# ================= TITLE =================


st.title("💳 PAYTRACK")

st.write(
    "Gestion simple de factures"
)



# ================= MENU =================


menu = st.sidebar.selectbox(

    "Menu",

    [
        "📋 Factures",
        "➕ Nouvelle facture"
    ]

)



# ================= ADD =================


if menu == "➕ Nouvelle facture":


    st.subheader(
        "Créer une facture"
    )


    client = st.text_input(
        "Client"
    )


    amount = st.number_input(
        "Montant (€)",
        min_value=0.0,
        step=0.01
    )


    created = st.date_input(
        "Date",
        date.today()
    )


    if st.button(
        "Créer la facture"
    ):


        if client and amount > 0:


            conn = get_db()


            conn.execute(

            """
            INSERT INTO invoices
            (client,amount,status,created_at)

            VALUES (?,?,?,?)

            """,

            (

            client,

            amount,

            "UNPAID",

            str(created)

            )

            )


            conn.commit()

            conn.close()


            st.success(
                "Facture créée !"
            )


            st.rerun()


        else:

            st.error(
                "Veuillez remplir les informations"
            )



# ================= LIST =================


if menu == "📋 Factures":


    st.subheader(
        "Liste des factures"
    )


    conn = get_db()


    invoices = conn.execute(

        """
        SELECT *

        FROM invoices

        ORDER BY id DESC

        """

    ).fetchall()


    conn.close()



    if not invoices:

        st.info(
            "Aucune facture"
        )


    for inv in invoices:


        col1, col2, col3, col4, col5 = st.columns(
            [2,2,2,2,1]
        )


        col1.write(
            f"#{inv['id']} - {inv['client']}"
        )


        col2.write(
            f"{inv['amount']} €"
        )


        col3.write(
            inv["created_at"]
        )


        if inv["status"] == "PAID":

            col4.success(
                "✔ PAYÉ"
            )

        else:

            col4.error(
                "❌ NON PAYÉ"
            )


        if col5.button(
            "🔁",
            key=f"toggle{inv['id']}"
        ):


            conn=get_db()


            new_status = (

                "PAID"

                if inv["status"]=="UNPAID"

                else

                "UNPAID"

            )


            conn.execute(

                """
                UPDATE invoices

                SET status=?

                WHERE id=?

                """,

                (
                    new_status,
                    inv["id"]
                )

            )


            conn.commit()

            conn.close()


            st.rerun()



        col6, col7 = st.columns(2)


        if col6.button(
            "📄 PDF",
            key=f"pdf{inv['id']}"
        ):


            filename = generate_pdf(inv)


            with open(filename,"rb") as file:


                col6.download_button(

                    "Télécharger",

                    file,

                    file_name=os.path.basename(filename)

                )



        if col7.button(
            "🗑 Supprimer",
            key=f"delete{inv['id']}"
        ):


            conn=get_db()


            conn.execute(

                "DELETE FROM invoices WHERE id=?",

                (inv["id"],)

            )


            conn.commit()

            conn.close()


            st.rerun()
