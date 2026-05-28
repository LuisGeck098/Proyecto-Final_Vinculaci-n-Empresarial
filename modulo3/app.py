import os, json, time
from flask import Flask, render_template, request, redirect, url_for, session, abort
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

CRITERIA_LABELS = {
    'limpieza':'Limpieza','mobiliario':'Mobiliario','pantalla':'Pantalla',
    'pizarron':'Pizarrón','bote_basura':'Bote de basura',
    'limpieza_general':'Limpieza general','estado_sanitarios':'Estado sanitarios',
    'papel_higienico':'Papel higiénico','jabon':'Jabón',
    'funcionamiento_llaves':'Llaves en mal estado',
    'estado_jardineria':'Jardinería','mobiliario_exterior':'Mobiliario exterior',
    'iluminacion':'Iluminación','accesibilidad':'Accesibilidad',
}
BOOL_FIELDS = {'pantalla','pizarron','bote_basura','papel_higienico','jabon','iluminacion','accesibilidad'}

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
    return redirect(url_for('lista_reportes'))

@app.route('/reportes')
@login_required
def lista_reportes():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""SELECT id, report_date, reporter_name, location_type, building, room, status
                   FROM reports ORDER BY status ASC, created_at DESC""")
    reportes = cur.fetchall()
    cur.close(); db.close()
    return render_template('lista.html',
        reportes=reportes,
        user=session.get('name', session.get('user')),
        role=session.get('role'))

@app.route('/reporte/<int:id>', methods=['GET'])
@login_required
def ver_reporte(id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM reports WHERE id=%s", (id,))
    reporte = cur.fetchone()
    cur.close(); db.close()
    if not reporte:
        abort(404)
    reporte['evaluations'] = json.loads(reporte['evaluations']) if reporte['evaluations'] else {}
    return render_template('detalle.html',
        reporte=reporte,
        user=session.get('name', session.get('user')),
        role=session.get('role'),
        criteria_labels=CRITERIA_LABELS,
        bool_fields=BOOL_FIELDS)

@app.route('/reporte/<int:id>/atender', methods=['POST'])
@login_required
def atender(id):
    if session.get('role') not in ('technician', 'admin'):
        abort(403)
    attended_by    = request.form.get('attended_by', '').strip()
    attended_at    = request.form.get('attended_at', '').strip()
    attendance_notes = request.form.get('attendance_notes', '').strip()
    db = get_db()
    cur = db.cursor()
    cur.execute("""UPDATE reports SET status='attended', attended_by=%s,
                   attended_at=%s, attendance_notes=%s WHERE id=%s""",
                (attended_by, attended_at, attendance_notes, id))
    db.commit(); cur.close(); db.close()
    return redirect(url_for('ver_reporte', id=id))

@app.route('/logout')
def logout():
    session.clear()
    return redirect('http://localhost:5000/login')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)  