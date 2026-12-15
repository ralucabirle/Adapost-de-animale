import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from datetime import date
import ai_engine

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__, template_folder=os.path.join(BASE_DIR, "templates"))
app.secret_key = "cheie_secreta_adapost_baia_mare"

# Date conectare administrator
ADMIN_USER = "admin"
ADMIN_PASS = "baiamare2026"

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "mysqlparola",  # <-- PUNE PAROLA TA DE MYSQL AICI (daca ai)
    "database": "retea_adaposturi_animale"
}

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("is_admin"):
            flash("Te rugăm să te autentifici ca administrator pentru a accesa această secțiune.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

# --- AUTENTIFICARE ADMINISTRATOR ---
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if username == ADMIN_USER and password == ADMIN_PASS:
            session["is_admin"] = True
            session["admin_name"] = "Administrator Rețea Baia Mare"
            flash("Autentificare reușită! Bine ai venit în panoul de administrare.", "success")
            return redirect(url_for("administrare"))
        else:
            flash("Nume de utilizator sau parolă incorecte!", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Te-ai deconectat din contul de administrator.", "info")
    return redirect(url_for("index"))

# 1. PAGINA PRINCIPALA (DOAR CELE 2 ADAPOSTURI + ACCES IA)
@app.route("/")
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT ad.*,
               COUNT(a.id_animal) AS animale_cazate,
               SUM(CASE WHEN a.status = 'disponibil' THEN 1 ELSE 0 END) AS animale_disponibile
        FROM adaposturi ad
        LEFT JOIN sectoare s ON ad.id_adapost = s.id_adapost
        LEFT JOIN animale a ON s.id_sector = a.id_sector AND a.status != 'adoptat'
        GROUP BY ad.id_adapost
    """)
    adaposturi = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("index.html", adaposturi=adaposturi)

# 2. PAGINA DEDICATA UNUI ADAPOST
@app.route("/adapost/<int:id_adapost>")
def pagina_adapost(id_adapost):
    conn = get_db_connection()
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

# 3. PAGINA DE ADOPTIE
@app.route("/adopta/<int:id_animal>", methods=["GET", "POST"])
def adopta_animal(id_animal):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        nume = request.form["nume"].strip()
        prenume = request.form["prenume"].strip()
        cnp = request.form["cnp"].strip()
        telefon = request.form["telefon"].strip()
        email = request.form.get("email", "").strip()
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
                """, (nume, prenume, cnp, telefon, email or None, adresa))
                id_adoptator = cursor.lastrowid

            nr_contract = f"CTR-2026-{id_animal:03d}"
            cursor.execute("""
                INSERT INTO adoptii (id_animal, id_adoptator, data_adoptie, numar_contract, taxa_adoptie)
                VALUES (%s, %s, %s, %s, %s)
            """, (id_animal, id_adoptator, date.today(), nr_contract, 0.00))

            cursor.execute("UPDATE animale SET status = 'adoptat' WHERE id_animal = %s", (id_animal,))
            conn.commit()
            flash(f"Felicitări, {prenume}! Cererea de adopție a fost înregistrată (Contract {nr_contract}).", "success")
            return redirect(url_for("index"))
        except Exception as e:
            conn.rollback()
            flash(f"Eroare la procesarea adopției: {e}", "danger")

    cursor.execute("""
        SELECT a.*, ad.nume_adapost, ad.id_adapost
        FROM animale a
        JOIN sectoare s ON a.id_sector = s.id_sector
        JOIN adaposturi ad ON s.id_adapost = ad.id_adapost
        WHERE a.id_animal = %s
    """, (id_animal,))
    animal = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template("adopta.html", animal=animal)

# 4. PAGINA ASISTENTULUI IA
@app.route("/asistent-ia", methods=["GET", "POST"])
def asistent_ia():
    rezultate_pref = None
    rezultate_nlp = None
    nume_curent = ""

    if request.method == "POST":
        mod = request.form.get("mod_ia")
        nume = request.form.get("nume", "").strip()
        prenume = request.form.get("prenume", "").strip()
        cnp = request.form.get("cnp", "").strip()
        telefon = request.form.get("telefon", "").strip()
        adresa = request.form.get("adresa", "").strip() or "Baia Mare"
        nume_curent = f"{prenume} {nume}"

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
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
        cursor.close()
        conn.close()

        if mod == "preferinte":
            pref = {
                "specie": request.form["specie"],
                "talie": request.form["talie"],
                "sex": request.form["sex"],
                "rasa": request.form.get("rasa", ""),
                "varsta_max": int(request.form.get("varsta_max", 3)),
                "sterilizat": 1
            }
            rezultate_pref = ai_engine.recomanda_dupa_preferinte(DB_CONFIG, id_adoptator, pref)
        elif mod == "nlp":
            descriere = request.form["descriere_client"]
            rezultate_nlp = ai_engine.recomanda_dupa_descriere(DB_CONFIG, id_adoptator, descriere)

    return render_template("asistent_ia.html", rezultate_pref=rezultate_pref, rezultate_nlp=rezultate_nlp, nume_curent=nume_curent)

# 5. PANOU ADMINISTRARE PROTEJAT (ANIMALE + MEDICAL + STOCURI + ADOPTII)
@app.route("/administrare")
@admin_required
def administrare():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Lista animale
    cursor.execute("""
        SELECT a.*, s.denumire AS sector, ad.nume_adapost
        FROM animale a
        LEFT JOIN sectoare s ON a.id_sector = s.id_sector
        LEFT JOIN adaposturi ad ON s.id_adapost = ad.id_adapost
        ORDER BY a.id_animal DESC
    """)
    animale = cursor.fetchall()

    # Lista sectoare
    cursor.execute("""
        SELECT s.id_sector, s.denumire, ad.nume_adapost
        FROM sectoare s JOIN adaposturi ad ON s.id_adapost = ad.id_adapost
    """)
    sectoare = cursor.fetchall()

    # Lista medici veterinari
    cursor.execute("""
        SELECT ang.*, ad.nume_adapost
        FROM angajati ang JOIN adaposturi ad ON ang.id_adapost = ad.id_adapost
        WHERE ang.functie = 'veterinar'
    """)
    veterinari = cursor.fetchall()

    # Istoric fise medicale
    cursor.execute("""
        SELECT f.*, a.nume AS nume_animal, a.specie, CONCAT(ang.nume, ' ', ang.prenume) AS medic
        FROM fise_medicale f
        JOIN animale a ON f.id_animal = a.id_animal
        JOIN angajati ang ON f.id_angajat = ang.id_angajat
        ORDER BY f.data_consultatie DESC, f.id_fisa DESC
    """)
    fise_medicale = cursor.fetchall()

    # Istoric vaccinari
    cursor.execute("""
        SELECT v.*, a.nume AS nume_animal, a.specie
        FROM vaccinari v
        JOIN animale a ON v.id_animal = a.id_animal
        ORDER BY v.data_administrare DESC, v.id_vaccin DESC
    """)
    vaccinari = cursor.fetchall()

    # Stocuri hrana si medicamente
    cursor.execute("""
        SELECT st.*, ad.nume_adapost
        FROM stocuri st
        JOIN adaposturi ad ON st.id_adapost = ad.id_adapost
        ORDER BY ad.id_adapost, st.categorie
    """)
    stocuri = cursor.fetchall()

    # Adaposturi pentru select
    cursor.execute("SELECT * FROM adaposturi")
    adaposturi = cursor.fetchall()

    # Contracte de adoptie incheiate
    cursor.execute("""
        SELECT adp.*, a.nume AS nume_animal, a.specie,
               CONCAT(opt.nume, ' ', opt.prenume) AS nume_adoptator, opt.telefon,
               sh.nume_adapost
        FROM adoptii adp
        JOIN animale a ON adp.id_animal = a.id_animal
        JOIN adoptatori opt ON adp.id_adoptator = opt.id_adoptator
        JOIN sectoare s ON a.id_sector = s.id_sector
        JOIN adaposturi sh ON s.id_adapost = sh.id_adapost
        ORDER BY adp.data_adoptie DESC
    """)
    adoptii = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template(
        "administrare.html",
        animale=animale, sectoare=sectoare, veterinari=veterinari,
        fise_medicale=fise_medicale, vaccinari=vaccinari,
        stocuri=stocuri, adaposturi=adaposturi, adoptii=adoptii
    )

# --- OPERATII CRUD ANIMALE ---
@app.route("/adauga_animal", methods=["POST"])
@admin_required
def adauga_animal():
    conn = get_db_connection()
    cursor = conn.cursor()
    imagine = request.form.get("imagine_url", "").strip()
    if not imagine:
        imagine = "https://images.unsplash.com/photo-1543466835-00a7907e9de1?w=600" if request.form["specie"] == "caine" else "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba?w=600"
    try:
        cursor.execute("""
            INSERT INTO animale (id_sector, nume, specie, rasa, talie, varsta_ani, sex, sterilizat, numar_microcip, data_intrare, status, descriere_temperament, imagine_url)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'disponibil', %s, %s)
        """, (
            request.form["id_sector"], request.form["nume"], request.form["specie"],
            request.form["rasa"] or "Metis", request.form["talie"], request.form["varsta_ani"],
            request.form["sex"], 1 if "sterilizat" in request.form else 0,
            request.form["numar_microcip"] or None, date.today(),
            request.form["descriere_temperament"], imagine
        ))
        conn.commit()
        flash("Animal adăugat cu succes!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Eroare la adăugare: {e}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("administrare"))

@app.route("/actualizeaza_status/<int:id_animal>", methods=["POST"])
@admin_required
def actualizeaza_status(id_animal):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE animale SET status = %s WHERE id_animal = %s", (request.form["status"], id_animal))
    conn.commit()
    cursor.close()
    conn.close()
    flash("Status actualizat!", "info")
    return redirect(url_for("administrare"))

@app.route("/sterge_animal/<int:id_animal>", methods=["POST"])
@admin_required
def sterge_animal(id_animal):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM animale WHERE id_animal = %s", (id_animal,))
        conn.commit()
        flash("Animal șters din evidență!", "warning")
    except Exception as e:
        conn.rollback()
        flash(f"Nu se poate șterge (animalul are contract de adopție): {e}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("administrare"))

# --- OPERATII CABINET VETERINAR (FISE MEDICALE & VACCINARI) ---
@app.route("/adauga_fisa_medicala", methods=["POST"])
@admin_required
def adauga_fisa_medicala():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO fise_medicale (id_animal, id_angajat, data_consultatie, diagnostic, tratament, cost_estimat)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            request.form["id_animal"], request.form["id_angajat"], date.today(),
            request.form["diagnostic"], request.form["tratament"], request.form.get("cost_estimat", 0)
        ))
        if "pune_in_tratament" in request.form:
            cursor.execute("UPDATE animale SET status = 'tratament' WHERE id_animal = %s", (request.form["id_animal"],))
        conn.commit()
        flash("Fișă medicală înregistrată cu succes!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Eroare medicală: {e}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("administrare"))

@app.route("/adauga_vaccin", methods=["POST"])
@admin_required
def adauga_vaccin():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        rapel = request.form.get("data_rapel") or None
        cursor.execute("""
            INSERT INTO vaccinari (id_animal, nume_vaccin, data_administrare, data_rapel)
            VALUES (%s, %s, %s, %s)
        """, (request.form["id_animal"], request.form["nume_vaccin"], date.today(), rapel))
        conn.commit()
        flash("Vaccinare înregistrată în carnetul digital!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Eroare vaccinare: {e}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("administrare"))

# --- OPERATII STOCURI HRANA & MEDICAMENTE ---
@app.route("/actualizeaza_stoc/<int:id_stoc>", methods=["POST"])
@admin_required
def actualizeaza_stoc(id_stoc):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        operatie = request.form["operatie"]
        cant = float(request.form["cantitate_modificare"])
        if operatie == "adauga":
            cursor.execute("UPDATE stocuri SET cantitate = cantitate + %s, ultima_actualizare = %s WHERE id_stoc = %s", (cant, date.today(), id_stoc))
        else:
            cursor.execute("UPDATE stocuri SET cantitate = GREATEST(0, cantitate - %s), ultima_actualizare = %s WHERE id_stoc = %s", (cant, date.today(), id_stoc))
        conn.commit()
        flash("Stoc actualizat cu succes!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Eroare actualizare stoc: {e}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("administrare"))

@app.route("/adauga_produs_stoc", methods=["POST"])
@admin_required
def adauga_produs_stoc():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO stocuri (id_adapost, denumire_produs, categorie, cantitate, unitate_masura, prag_minim, ultima_actualizare)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            request.form["id_adapost"], request.form["denumire_produs"], request.form["categorie"],
            request.form["cantitate"], request.form["unitate_masura"], request.form["prag_minim"], date.today()
        ))
        conn.commit()
        flash("Produs nou adăugat în gestiunea stocurilor!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Eroare stoc nou: {e}", "danger")
    finally:
        cursor.close()
        conn.close()
    return redirect(url_for("administrare"))

if __name__ == "__main__":
    app.run(debug=True)