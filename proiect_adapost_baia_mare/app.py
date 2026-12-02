from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
import pandas as pd
from datetime import date
import random
from ai_engine import recomanda_dupa_preferinte, recomanda_dupa_descriere

import os
app = Flask(__name__, template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates"))
app.secret_key = "cheie_secreta_adapost_baia_mare"

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "mysqlparola",
    "database": "retea_adaposturi_animale",
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


# 1. PAGINA PRINCIPALA (Doar prezentarea adaposturilor + buton IA)
@app.route("/")
def index():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT ad.id_adapost, ad.nume_adapost, ad.oras, ad.adresa, ad.telefon, ad.capacitate_totala,
               COUNT(CASE WHEN a.status = 'disponibil' THEN 1 END) AS animale_disponibile,
               COUNT(CASE WHEN a.status != 'adoptat' THEN 1 END) AS animale_cazate
        FROM adaposturi ad
        LEFT JOIN sectoare s ON ad.id_adapost = s.id_adapost
        LEFT JOIN animale a ON s.id_sector = a.id_sector
        GROUP BY ad.id_adapost
    """)
    adaposturi = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template("index.html", adaposturi=adaposturi)


# 2. PAGINA SEPARATA DE ADMINISTRARE BAZA DE DATE (CRUD)
@app.route("/administrare")
def administrare():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT a.*, s.denumire AS sector, ad.nume_adapost
        FROM animale a
        LEFT JOIN sectoare s ON a.id_sector = s.id_sector
        LEFT JOIN adaposturi ad ON s.id_adapost = ad.id_adapost
        ORDER BY a.id_animal DESC
    """)
    animale = cursor.fetchall()

    cursor.execute("""
        SELECT s.id_sector, s.denumire, ad.nume_adapost
        FROM sectoare s JOIN adaposturi ad ON s.id_adapost = ad.id_adapost
    """)
    sectoare = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template("administrare.html", animale=animale, sectoare=sectoare)


# 3. PAGINA DEDICATA FIECARUI ADAPOST
@app.route("/adapost/<int:id_adapost>")
def pagina_adapost(id_adapost):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM adaposturi WHERE id_adapost = %s", (id_adapost,))
    adapost = cursor.fetchone()

    cursor.execute("""
        SELECT a.*, s.denumire AS sector
        FROM animale a
        JOIN sectoare s ON a.id_sector = s.id_sector
        WHERE s.id_adapost = %s
        ORDER BY FIELD(a.status, 'disponibil', 'tratament', 'carantina', 'adoptat'), a.id_animal DESC
    """, (id_adapost,))
    animale = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template("adapost.html", adapost=adapost, animale=animale)


# 4. PAGINA FORMULAR ADOPTIE ("Vreau sa adopt")
@app.route("/adopta/<int:id_animal>", methods=["GET", "POST"])
def adopta_animal(id_animal):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        nume = request.form["nume"].strip()
        prenume = request.form["prenume"].strip()
        cnp = request.form["cnp"].strip()
        telefon = request.form["telefon"].strip()
        email = request.form["email"].strip() or None
        adresa = request.form["adresa"].strip()

        try:
            cursor.execute("SELECT id_adoptator FROM adoptatori WHERE cnp = %s", (cnp,))
            existent = cursor.fetchone()
            if existent:
                id_adoptator = existent["id_adoptator"]
            else:
                cursor.execute("""
                    INSERT INTO adoptatori (nume, prenume, cnp, telefon, email, adresa)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (nume, prenume, cnp, telefon, email, adresa))
                id_adoptator = cursor.lastrowid

            nr_contract = f"CTR-2026-{random.randint(100, 999)}"
            cursor.execute("""
                INSERT INTO adoptii (id_animal, id_adoptator, data_adoptie, numar_contract, taxa_adoptie)
                VALUES (%s, %s, %s, %s, 0.00)
            """, (id_animal, id_adoptator, date.today(), nr_contract))

            cursor.execute("UPDATE animale SET status = 'adoptat' WHERE id_animal = %s", (id_animal,))
            conn.commit()
            flash(f"Felicitări, {prenume}! Cererea de adopție a fost înregistrată cu succes (Contract: {nr_contract}).", "success")
            cursor.close()
            conn.close()
            return redirect(url_for("index"))
        except mysql.connector.Error as err:
            conn.rollback()
            flash(f"Eroare la înregistrarea adopției: {err.msg}", "danger")

    cursor.execute("""
        SELECT a.*, s.denumire AS sector, ad.nume_adapost, ad.id_adapost
        FROM animale a
        JOIN sectoare s ON a.id_sector = s.id_sector
        JOIN adaposturi ad ON s.id_adapost = ad.id_adapost
        WHERE a.id_animal = %s
    """, (id_animal,))
    animal = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template("adopta.html", animal=animal)


# 5. PAGINA DEDICATA ASISTENTULUI IA (cu inregistrare adoptator nou pe loc)
@app.route("/asistent-ia", methods=["GET", "POST"])
def asistent_ia():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    rezultate_pref = None
    rezultate_nlp = None
    nume_curent = ""

    if request.method == "POST":
        nume = request.form["nume"].strip()
        prenume = request.form["prenume"].strip()
        cnp = request.form["cnp"].strip()
        telefon = request.form["telefon"].strip()
        adresa = request.form["adresa"].strip() or "Baia Mare"
        nume_curent = f"{prenume} {nume}"

        # Verificam daca adoptatorul exista deja dupa CNP; daca nu, il inscriem acum in BD
        cursor.execute("SELECT id_adoptator FROM adoptatori WHERE cnp = %s", (cnp,))
        existent = cursor.fetchone()
        if existent:
            id_adoptator = existent["id_adoptator"]
        else:
            cursor.execute("""
                INSERT INTO adoptatori (nume, prenume, cnp, telefon, adresa)
                VALUES (%s, %s, %s, %s, %s)
            """, (nume, prenume, cnp, telefon, adresa))
            conn.commit()
            id_adoptator = cursor.lastrowid

        df_animale = pd.read_sql("""
            SELECT a.*, s.denumire AS sector, ad.nume_adapost, ad.id_adapost
            FROM animale a
            JOIN sectoare s ON a.id_sector = s.id_sector
            JOIN adaposturi ad ON s.id_adapost = ad.id_adapost
            WHERE a.status = 'disponibil'
        """, conn)

        mod_ia = request.form.get("mod_ia")

        if mod_ia == "preferinte":
            preferinte = {
                "specie": request.form["specie"],
                "talie": request.form["talie"],
                "sex": request.form["sex"],
                "rasa": request.form.get("rasa", ""),
                "varsta_max": request.form.get("varsta_max", 3),
                "sterilizat": request.form.get("sterilizat", "da"),
            }
            rezultate_pref = recomanda_dupa_preferinte(df_animale, preferinte)
            for r in rezultate_pref:
                cursor.execute("""
                    INSERT INTO recomandari_adoptie (id_adoptator, id_animal, tip_recomandare, scor_compatibilitate)
                    VALUES (%s, %s, 'preferinte', %s)
                """, (id_adoptator, int(r["id_animal"]), float(r["scor"])))
            conn.commit()

        elif mod_ia == "nlp":
            descriere_client = request.form["descriere_client"]
            rezultate_nlp = recomanda_dupa_descriere(df_animale, descriere_client)
            for r in rezultate_nlp:
                cursor.execute("""
                    INSERT INTO recomandari_adoptie (id_adoptator, id_animal, tip_recomandare, scor_compatibilitate)
                    VALUES (%s, %s, 'descriere_nlp', %s)
                """, (id_adoptator, int(r["id_animal"]), float(r["scor"])))
            conn.commit()

    cursor.close()
    conn.close()
    return render_template(
        "asistent_ia.html",
        rezultate_pref=rezultate_pref,
        rezultate_nlp=rezultate_nlp,
        nume_curent=nume_curent,
    )

# --- OPERATII CRUD PENTRU ANIMALE (redirectioneaza catre /administrare) ---
@app.route("/adauga_animal", methods=["POST"])
def adauga_animal():
    conn = get_connection()
    cursor = conn.cursor()
    imagine_default = (
        "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?w=600"
        if request.form["specie"] == "pisica"
        else "https://images.unsplash.com/photo-1543466835-00a7907e9de1?w=600"
    )
    imagine_url = request.form.get("imagine_url", "").strip() or imagine_default

    sql = """
        INSERT INTO animale (id_sector, nume, specie, rasa, talie, varsta_ani, sex, sterilizat, numar_microcip, data_intrare, status, descriere_temperament, imagine_url)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'disponibil', %s, %s)
    """
    valori = (
        request.form["id_sector"],
        request.form["nume"],
        request.form["specie"],
        request.form["rasa"] or "Metis",
        request.form["talie"],
        int(request.form["varsta_ani"]),
        request.form["sex"],
        1 if request.form.get("sterilizat") else 0,
        request.form["numar_microcip"] or None,
        date.today(),
        request.form["descriere_temperament"],
        imagine_url,
    )
    try:
        cursor.execute(sql, valori)
        conn.commit()
        flash("Animalul a fost înregistrat cu succes!", "success")
    except mysql.connector.Error as err:
        flash(f"Eroare baza de date: {err.msg}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("administrare"))


@app.route("/actualizeaza_status/<int:id_animal>", methods=["POST"])
def actualizeaza_status(id_animal):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE animale SET status = %s WHERE id_animal = %s", (request.form["status"], id_animal))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Statusul animalului a fost actualizat!", "info")
    return redirect(url_for("administrare"))


@app.route("/sterge_animal/<int:id_animal>", methods=["POST"])
def sterge_animal(id_animal):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM animale WHERE id_animal = %s", (id_animal,))
        conn.commit()
        flash("Înregistrarea animalului a fost ștearsă.", "warning")
    except mysql.connector.Error as err:
        flash(f"Nu se poate șterge (animalul are contract de adopție): {err.msg}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("administrare"))


if __name__ == "__main__":
    app.run(debug=True)