import os, time
from flask import Flask, render_template, request, redirect, url_for, session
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

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user' not in session:
            return redirect('http://localhost:5000/login')
        return f(*args, **kwargs)
    return decorated

@app.route('/')
def index():
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
@login_required
def dashboard():
    location_filter = request.args.get('location', '')
    status_filter   = request.args.get('status', '')
    search          = request.args.get('search', '')
    page            = int(request.args.get('page', 1))
    per_page        = 8
    offset          = (page - 1) * per_page

    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("SELECT COUNT(*) as t FROM reports")
    total = cur.fetchone()['t']
    cur.execute("SELECT COUNT(*) as t FROM reports WHERE status='pending'")
    pendientes = cur.fetchone()['t']
    cur.execute("SELECT COUNT(*) as t FROM reports WHERE status='attended'")
    atendidos = cur.fetchone()['t']
    pct = round(atendidos / total * 100) if total else 0

    conditions, params = [], []
    if location_filter:
        conditions.append("location_type=%s"); params.append(location_filter)
    if status_filter:
        conditions.append("status=%s"); params.append(status_filter)
    if search:
        conditions.append("(reporter_name LIKE %s OR building LIKE %s OR room LIKE %s)")
        params.extend([f'%{search}%']*3)

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    cur.execute(f"SELECT COUNT(*) as t FROM reports {where}", params)
    total_f = cur.fetchone()['t']
    total_pages = max(1, (total_f + per_page - 1) // per_page)

    cur.execute(f"""SELECT id, report_date, reporter_name, location_type, building, room, status
                    FROM reports {where} ORDER BY created_at DESC LIMIT %s OFFSET %s""",
                params + [per_page, offset])
    reportes = cur.fetchall()
    cur.close(); db.close()

    return render_template('dashboard.html',
        user=session.get('name', session.get('user')),
        total=total, pendientes=pendientes, atendidos=atendidos, pct=pct,
        reportes=reportes, location_filter=location_filter,
        status_filter=status_filter, search=search,
        page=page, total_pages=total_pages)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('http://localhost:5000/login')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)