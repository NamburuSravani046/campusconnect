from flask import Flask, render_template, request, redirect, session
import sqlite3
import random

app = Flask(__name__)
app.secret_key = "secret123"


# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        anon_id TEXT,
        name TEXT,
        email TEXT,
        department TEXT,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS schedule(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        day TEXT,
        time_slot TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS connections(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sender TEXT,
        receiver TEXT,
        status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sender TEXT,
        receiver TEXT,
        message TEXT
    )
    """)

    conn.commit()
    conn.close()


# ---------- HOME ----------
@app.route('/')
def home():
    return render_template("home.html")


# ---------- REGISTER ----------
@app.route('/register', methods=['GET','POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        department = request.form['department']
        password = request.form['password']

        anon_id = "Student_" + str(random.randint(100,999))

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (anon_id,name,email,department,password) VALUES (?,?,?,?,?)",
            (anon_id,name,email,department,password)
        )

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template("register.html")


# ---------- LOGIN ----------
@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT name FROM users WHERE email=? AND password=?",
            (email,password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            session['user'] = user[0]
            return redirect('/dashboard')
        else:
            return "Invalid Email or Password"

    return render_template("login.html")


# ---------- DASHBOARD ----------
@app.route('/dashboard')
def dashboard():

    if 'user' in session:
        return render_template("dashboard.html", user=session['user'])

    return redirect('/login')


# ---------- LOGOUT ----------
@app.route('/logout')
def logout():
    session.pop('user',None)
    return redirect('/')


# ---------- ADD SCHEDULE ----------
@app.route('/schedule', methods=['GET','POST'])
def schedule():

    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':

        day = request.form['day']
        time_slot = request.form['time_slot']

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO schedule (user,day,time_slot) VALUES (?,?,?)",
            (session['user'],day,time_slot)
        )

        conn.commit()
        conn.close()

        return redirect('/dashboard')

    return render_template("schedule.html")


# ---------- FIND FRIENDS ----------
@app.route('/matches')
def matches():

    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT anon_id FROM users WHERE name != ?",
        (session['user'],)
    )

    matches = cursor.fetchall()

    conn.close()

    return render_template("matches.html", matches=matches)


# ---------- CHAT ----------
@app.route('/chat/<receiver>', methods=['GET','POST'])
def chat(receiver):

    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    if request.method == 'POST':
        message = request.form['message']

        cursor.execute(
            "INSERT INTO messages (sender,receiver,message) VALUES (?,?,?)",
            (session['user'], receiver, message)
        )

        conn.commit()

    cursor.execute("""
    SELECT sender,message FROM messages
    WHERE (sender=? AND receiver=?)
    OR (sender=? AND receiver=?)
    """,(session['user'],receiver,receiver,session['user']))

    chats = cursor.fetchall()

    conn.close()

    return render_template("chat.html", chats=chats, receiver=receiver)
@app.route('/requests')
def requests_page():

    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
    "SELECT anon_id FROM users WHERE name=?",
    (session['user'],)
    )

    my_id = cursor.fetchone()[0]

    cursor.execute(
    "SELECT sender,id FROM connections WHERE receiver=? AND status='pending'",
    (my_id,)
    )

    requests = cursor.fetchall()

    conn.close()

    return render_template("requests.html", requests=requests)
@app.route('/profile')
def profile():

    if 'user' not in session:
        return redirect('/login')

    return render_template("profile.html", user=session['user'])


# ---------- RUN SERVER ----------
if __name__ == '__main__':
    init_db()
    app.run(debug=True)