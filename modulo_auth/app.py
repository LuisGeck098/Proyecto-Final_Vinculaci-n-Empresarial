import os, time
from flask import Flask, render_template, request, redirect, session
from flask_session import Session
import mysql.connector
import redis

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev')

# Configurar Redis para sesiones compartidas
app.config['SESSION_TYPE'] = 'redis'
app.config['SESSION_REDIS'] = redis.from_url(os.environ.get('REDIS_URL', 'redis://localhost:6379/0'))
app.config['SESSION_PERMANENT'] = False
app.config['PERMANENT_SESSION_LIFETIME'] = 3600

Session(app)

REDIRECT_MAP = {
    'reporter':   'http://localhost:5001',
    'admin':      'http://localhost:5002',
    'technician': 'http://localhost:5003',
}

def get_db():
    for _ in range(10):
        try:
            return mysql.connector.connect(
                host=os.environ.get('DB_HOST', 'db'),
                user=os.environ.get('DB_USER', 'root'),
                password=os.environ.get('DB_PASSWORD', 'rootpass'),
                database=os.environ.get('DB_NAME', 'eduinspect')
            )
        except mysql.connector.Error:
            time.sleep(2)
    raise Exception("No se pudo conectar a MySQL")

@app.route('/')
def index():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        user = cur.fetchone()
        cur.close(); db.close()
        if user:
            session['user'] = user['username']
            session['role'] = user['role']
            session['name'] = user.get('full_name', user['username'])
            dest = REDIRECT_MAP.get(user['role'], 'http://localhost:5001')
            return redirect(dest)
        error = "Usuario o contraseña incorrectos"
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)