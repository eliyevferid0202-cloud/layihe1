
import mysql
from flask import Flask, request, render_template, redirect, session
from email_validator import validate_email, EmailNotValidError
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "my_super_secret_key_123"


@app.route('/')
def hello():
    return render_template("register.html")


@app.route('/profil')
def profil():
    if 'username' not in session or session['username'] is None:
        return redirect('/register')

    conn = mysql.connector.connect(
        host="localhost", user="root",
        password="", database="test"
    )
    cursor = conn.cursor()

    cursor.execute(
        "select * from melumatlar where user_id=%s",
        (session['username'],)
    )
    a = cursor.fetchone()



    cursor.execute("select * from is_yerleri where user_id=%s",(session['username'],))
    b = cursor.fetchall()

    cursor.execute("select * from tehsil_yerleri where user_id=%s", (session['username'],))
    c = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("profil.html", user=a,works=b,tehsil=c)



@app.route('/cv1')
def cv1():
    if 'username' not in session or session['username'] is None:
        return redirect('/register')

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="test"
    )

    cursor = conn.cursor()

    cursor.execute(
        "select * from melumatlar where user_id=%s",
        (session['username'],)
    )
    user = cursor.fetchone()

    if user is None:
        cursor.close()
        conn.close()
        return redirect('/profil')

    diller = user[8] if user[8] else ""
    diller = diller.split(",")

    cursor.execute(
        "select * from is_yerleri where user_id=%s",
        (session['username'],)
    )
    is_yerleri = cursor.fetchall()

    cursor.execute(
        "select * from tehsil_yerleri where user_id=%s",
        (session['username'],)
    )
    tehsil_yerleri = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "cv1.html",
        user=user,
        diller=diller,
        is_yerleri=is_yerleri,
        tehsil_yerleri=tehsil_yerleri
    )


@app.route('/profile', methods=['POST'])
def profil_post():

    if 'username' not in session or session['username'] is None:
        return redirect('/register')

    ad = request.form.get('ad', '')
    email = request.form.get('email', '')
    telefon = request.form.get('telefon', '')
    dogum_tarixi = request.form.get('dogum_tarixi', '')
    unvan = request.form.get('unvan', '')
    bilik = request.form.get('bilik', '')

    # Universitet sahəsi HTML-də olmasa belə xəta verməyəcək
    universitet = request.form.get('universitet', '')

    diller = request.form.get('diller', '')

    user_id = session['username']

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="test"
    )

    cursor = conn.cursor()

    cursor.execute(
        "select * from melumatlar where user_id=%s",
        (user_id,)
    )

    a = cursor.fetchone()

    if a is not None:

        cursor.execute("""
            UPDATE melumatlar
            SET ad=%s,
                email=%s,
                telefon=%s,
                dogum_tarixi=%s,
                bilik=%s,
                universitet=%s,
                unvan=%s,
                diller=%s
            WHERE user_id=%s
        """, (
            ad, email, telefon, dogum_tarixi,
            bilik, universitet, unvan, diller, user_id
        ))

    else:

        cursor.execute("""
            INSERT INTO melumatlar
            (ad,email,telefon,dogum_tarixi,bilik,
            universitet,unvan,diller,user_id)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            ad, email, telefon, dogum_tarixi,
            bilik, universitet, unvan, diller, user_id
        ))

    # Əvvəlki iş və təhsil məlumatlarını silirik
    cursor.execute(
        "DELETE FROM is_yerleri WHERE user_id=%s",
        (user_id,)
    )

    cursor.execute(
        "DELETE FROM tehsil_yerleri WHERE user_id=%s",
        (user_id,)
    )

    # İŞ TƏCRÜBƏLƏRİ
    is_yeri_sayi = int(request.form.get("is_yeri_sayi", 0))

    for i in range(1, is_yeri_sayi + 1):

        is_ad = request.form.get("is_yeri" + str(i), '')
        tarix1 = request.form.get("is_yeri_tarix1_" + str(i), '')
        tarix2 = request.form.get("is_yeri_tarix2_" + str(i), '')

        cursor.execute("""
            INSERT INTO is_yerleri
            (ad, tarix1, tarix2, user_id)
            VALUES (%s, %s, %s, %s)
        """, (is_ad, tarix1, tarix2, user_id))

    # TƏHSİL MƏLUMATLARI
    tehsil_sayi = int(request.form.get("tehsil_sayi", 0))

    for i in range(1, tehsil_sayi + 1):

        muessise = request.form.get("tehsil_mues_" + str(i), '')
        ixtisas = request.form.get("tehsil_ixtisas_" + str(i), '')
        tarix1 = request.form.get("tehsil_tarix1_" + str(i), '')
        tarix2 = request.form.get("tehsil_tarix2_" + str(i), '')

        cursor.execute("""
            INSERT INTO tehsil_yerleri
            (muessise, ixtisas, tarix1, tarix2, user_id)
            VALUES (%s, %s, %s, %s, %s)
        """, (muessise, ixtisas, tarix1, tarix2, user_id))

    conn.commit()

    cursor.close()
    conn.close()

    return str(is_yeri_sayi)


@app.route("/register", methods=["GET"])
def register1():
    return render_template(
        "register.html",
        user=session.get('username')
    )


@app.route("/exit", methods=["GET"])
def exit():
    session['username'] = None
    return redirect("/register")


@app.route('/register', methods=['POST'])
def register():

    username = request.form['username']
    password = request.form['password']
    repassword = request.form['repassword']
    email = request.form['email']

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="test"
    )

    cursor = conn.cursor()

    cursor.execute(
        "select * from users where email=%s",
        (email,)
    )

    a = cursor.fetchall()

    if len(a) > 0:
        return render_template("error.html", xeta="bu email artiq var")

    elif len(username) < 3:
        return render_template("error.html", xeta="username 30dan kicik")

    elif len(password) < 6:
        return render_template("error.html", xeta="parol 6-dan kicik ola bilmez")

    elif repassword != password:
        return render_template("error.html", xeta="parolun tekrari yalnizdir")

    else:
        try:
            validate_email(email, check_deliverability=False)

            password = generate_password_hash(password)

            cursor.execute(
                "insert into users(username,password,email) values (%s,%s,%s)",
                (username, password, email)
            )

            conn.commit()

            cursor.close()
            conn.close()

            return render_template("success.html")

        except EmailNotValidError:
            cursor.close()
            conn.close()
            return render_template("error.html", xeta="Email formati yalnisdir")


@app.route("/login", methods=['POST'])
def login():

    email = request.form['username']
    password = request.form['password']

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="test"
    )

    cursor = conn.cursor()

    cursor.execute(
        "select * from users where email=%s",
        (email,)
    )

    a = cursor.fetchone()

    cursor.close()
    conn.close()

    if a is not None and len(a) > 2 and a[2] is not None and check_password_hash(a[2], password):

        session['username'] = a[0]

        return redirect("/register")

    else:
        return render_template("error.html", xeta="parol yalnisdir")


if __name__ == '__main__':
    app.run(debug=True, port=5001)
