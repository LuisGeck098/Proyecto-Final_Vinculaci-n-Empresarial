import os
import json
import time
from flask import Flask, render_template, request, redirect, url_for, session
from flask_session import Session
import mysql.connector
import redis
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'clave_secreta_modulo1')

# Configurar Redis para sesiones compartidas (mismo Redis que el auth)
app.config['SESSION_TYPE'] = 'redis'
app.config['SESSION_REDIS'] = redis.from_url(os.environ.get('REDIS_URL', 'redis://redis:6379/0'))
app.config['SESSION_PERMANENT'] = False
app.config['PERMANENT_SESSION_LIFETIME'] = 3600

Session(app)

# ========== DATOS ANONIMIZADOS DEL EXCEL ==========

BUILDINGS = [
    'Bloque_J', 'Bloque_A1', 'Bloque_A2', 'Bloque_A3', 'Bloque_A4',
    'Bloque_A5', 'Bloque_A6', 'Bloque_A7', 'Bloque_A8', 'Bloque_A9',
    'Bloque_A10', 'Bloque_A11', 'Bloque_PG',
    'Laboratorios_Generales', 'Laboratorio_1', 'Laboratorio_2',
    'Laboratorio_3', 'Laboratorio_4', 'Centro_Tecnologico', 'Area_Medios'
]

SPACES_BY_BUILDING = {
    'Bloque_J': ['J-001', 'J-002', 'J-003', 'J-004', 'J-005', 'J-006', 'J-007'],
    'Bloque_A1': ['B1-001', 'B1-002', 'B1-003', 'B1-004', 'B1-005', 'B1-006', 'B1-007', 
                  'B1-008', 'B1-009', 'B1-010', 'B1-011', 'B1-012', 'B1-013', 'B1-014', 'B1-015'],
    'Bloque_A2': ['B2-001', 'B2-002', 'B2-003', 'B2-004', 'B2-005', 'B2-006', 'B2-007',
                  'B2-008', 'B2-009', 'B2-010', 'B2-011', 'B2-012', 'B2-013', 'B2-014', 'B2-015'],
    'Bloque_A3': ['B3-001', 'B3-002', 'B3-003', 'B3-004', 'B3-005', 'B3-006', 'B3-007',
                  'B3-008', 'B3-009', 'B3-010', 'B3-011', 'B3-012', 'B3-013', 'B3-014',
                  'B3-015', 'B3-016', 'B3-017', 'B3-018', 'B3-019'],
    'Bloque_A4': ['B4-001', 'B4-002', 'B4-003', 'B4-004', 'B4-005', 'B4-006', 'B4-007',
                  'B4-008', 'B4-009', 'B4-010', 'B4-011', 'B4-012'],
    'Bloque_A5': ['B5-001', 'B5-002', 'B5-003', 'B5-004', 'B5-005', 'B5-006', 'B5-007',
                  'B5-008', 'B5-009', 'B5-010', 'B5-011', 'B5-012', 'B5-013', 'B5-014',
                  'B5-015', 'B5-016', 'B5-017', 'B5-018', 'B5-019'],
    'Bloque_A6': ['B6-001', 'B6-002', 'B6-003', 'B6-004', 'B6-005', 'B6-006', 'B6-007',
                  'B6-008', 'B6-009', 'B6-010', 'B6-011', 'B6-012', 'B6-013', 'B6-014',
                  'B6-015', 'B6-016', 'B6-017', 'B6-018', 'B6-019', 'B6-020', 'B6-021'],
    'Bloque_A7': ['B7-001', 'B7-002', 'B7-003', 'B7-004', 'B7-005', 'B7-006', 'B7-007',
                  'B7-008', 'B7-009', 'B7-010', 'B7-011', 'B7-012', 'B7-013', 'B7-014',
                  'B7-015', 'B7-016', 'B7-017', 'B7-018'],
    'Bloque_A8': ['B8-001', 'B8-002', 'B8-003', 'B8-004', 'B8-005', 'B8-006', 'B8-007',
                  'B8-008', 'B8-009', 'B8-010', 'B8-011', 'B8-012', 'B8-013', 'B8-014',
                  'B8-015', 'B8-016', 'B8-017', 'B8-018', 'B8-019', 'B8-020', 'B8-021',
                  'B8-022', 'B8-023', 'B8-024', 'B8-025', 'B8-026', 'B8-027'],
    'Bloque_A9': ['B9-001', 'B9-002', 'B9-003', 'B9-004', 'B9-005', 'B9-006', 'B9-007',
                  'B9-008', 'B9-009', 'B9-010', 'B9-011', 'B9-012', 'B9-013', 'B9-014',
                  'B9-015', 'B9-016'],
    'Bloque_A10': ['B10-001', 'B10-002', 'B10-003', 'B10-004', 'B10-005', 'B10-006', 'B10-007',
                   'B10-008', 'B10-009', 'B10-010', 'B10-011', 'B10-012', 'B10-013', 'B10-014',
                   'B10-015', 'B10-016', 'B10-017', 'B10-018', 'B10-019', 'B10-020', 'B10-021',
                   'B10-022', 'B10-023'],
    'Bloque_A11': ['B11-001', 'B11-002', 'B11-003', 'B11-004', 'B11-005', 'B11-006', 'B11-007',
                   'B11-008', 'B11-009', 'B11-010', 'B11-011', 'B11-012', 'B11-013', 'B11-014',
                   'B11-015', 'B11-016', 'B11-017', 'B11-018', 'B11-019', 'B11-020', 'B11-021',
                   'B11-022', 'B11-023', 'B11-024', 'B11-025', 'B11-026', 'B11-027', 'B11-028',
                   'B11-029', 'B11-030', 'B11-031', 'B11-032', 'B11-033', 'B11-034'],
    'Bloque_PG': ['PG-001', 'PG-002', 'PG-003', 'PG-004', 'PG-005', 'PG-006', 'PG-007',
                  'PG-008', 'PG-009', 'PG-010', 'PG-011', 'PG-012', 'PG-013', 'PG-014',
                  'PG-015', 'PG-016', 'PG-017', 'PG-018', 'PG-019', 'PG-020', 'PG-021',
                  'PG-022', 'PG-023', 'PG-024', 'PG-025'],
    'Laboratorios_Generales': ['Lab. Experimental 1', 'Lab. Experimental 2', 'Lab. Experimental 3', 'Lab. Experimental 4'],
    'Laboratorio_1': ['Planta Baja - Área técnica 01', 'Planta Baja - Área técnica 02', 'Planta Baja - Área técnica 03',
                      'Planta Baja - Área técnica 04', 'Planta Baja - Área técnica 05', 'Planta Baja - Área técnica 06',
                      'Planta Baja - Área técnica 07', 'Planta Baja - Área técnica 08', 'Planta Baja - Área técnica 09',
                      'Planta Baja - Área técnica 10', '1er Piso - Área técnica 11', '1er Piso - Área técnica 12'],
    'Laboratorio_2': ['Planta Baja - Área técnica 01', 'Planta Baja - Área técnica 02', 'Planta Baja - Área técnica 03',
                      'Planta Baja - Área técnica 04', 'Planta Baja - Área técnica 05', 'Planta Baja - Área técnica 06',
                      'Planta Baja - Área técnica 07', 'Planta Baja - Área técnica 08'],
    'Laboratorio_3': ['Planta Baja - Área técnica 01', 'Planta Baja - Área técnica 02', 'Planta Baja - Área técnica 03',
                      'Planta Baja - Área técnica 04', 'Planta Baja - Área técnica 05', 'Planta Baja - Área técnica 06',
                      'Planta Baja - Área técnica 07', 'Planta Baja - Área técnica 08', 'Planta Baja - Área técnica 09',
                      'Planta Baja - Área técnica 10', '1er Piso - Área técnica 11', '1er Piso - Área técnica 12',
                      '1er Piso - Área técnica 13', '1er Piso - Área técnica 14', '1er Piso - Área técnica 15',
                      '1er Piso - Área técnica 16', '1er Piso - Área técnica 17', '1er Piso - Área técnica 18',
                      '1er Piso - Área técnica 19', '1er Piso - Área técnica 20', '2do Piso - Área técnica 21',
                      '2do Piso - Área técnica 22', '2do Piso - Área técnica 23', '2do Piso - Área técnica 24',
                      '2do Piso - Área técnica 25', '2do Piso - Área técnica 26', '2do Piso - Área técnica 27',
                      '2do Piso - Área técnica 28', '2do Piso - Área técnica 29', '2do Piso - Área técnica 30',
                      '2do Piso - Área técnica 31', '2do Piso - Área técnica 32', '2do Piso - Área técnica 33'],
    'Laboratorio_4': ['Planta Baja - Área técnica 01', 'Planta Baja - Área técnica 02', 'Planta Baja - Área técnica 03',
                      'Planta Baja - Área técnica 04', 'Planta Baja - Área técnica 05', 'Planta Baja - Área técnica 06',
                      'Planta Baja - Área técnica 07', 'Planta Baja - Área técnica 08', 'Planta Baja - Área técnica 09',
                      'Planta Baja - Área técnica 10', '1er Piso - Área técnica 11', '1er Piso - Área técnica 12',
                      '1er Piso - Área técnica 13', '1er Piso - Área técnica 14'],
    'Centro_Tecnologico': ['Aula 1', 'Aula 2', 'Aula 3', 'Aula 4', 'Aula 5', 'Aula 6', 'Aula 7', 'Aula 8', 'Aula 9'],
    'Area_Medios': ['Taller Audiovisual', 'Taller Editorial', 'Taller Multimedia']
}

BATHROOMS = [
    'Bloque Norte planta baja', 'Bloque Norte 1er piso', 'Bloque Norte 2do piso',
    'Bloque Sur 1er piso', 'Bloque Sur 2do piso', 'Bloque Sur planta baja',
    'Bloque Este 1er piso', 'Bloque Este 2do piso', 'Bloque Este planta baja',
    'Bloque Oeste 1er piso', 'Bloque Oeste 2do piso', 'Bloque Oeste planta baja',
    'Zona Académica 1er piso', 'Zona Académica 2do piso', 'Zona Académica planta baja',
    'Zona Administrativa 1er piso', 'Zona Administrativa 2do piso', 'Zona Administrativa planta baja',
    'Centro Documental', 'Centro Tecnológico 1er piso', 'Centro Tecnológico 2do piso',
    'Centro de Idiomas 2do piso', 'Edificio Multiusos 1er piso', 'Edificio Multiusos 2do piso',
    'Edificio Multiusos planta baja', 'Centro de Atención 1er piso', 'Centro de Atención 2do piso',
    'Centro de Atención planta baja', 'Anexo Norte', 'Edificio de Servicios 1er piso',
    'Edificio de Servicios 2do piso', 'Edificio de Servicios planta baja', 'Área de Extensión',
    'Torre Administrativa 1er piso', 'Torre Administrativa 2do piso', 'Torre Administrativa planta baja',
    'Kiosco Norte', 'Kiosco Oriente', 'Mixto', 'Multigénero', 'Laboratorio 1', 'Laboratorio 2',
    'Laboratorio 3 1er piso', 'Laboratorio 3 2do piso', 'Laboratorio 3 planta baja',
    'Laboratorio 4', 'Sala de personal', 'Auditorio principal'
]

COMMON_AREAS = [
    'Zona deportiva', 'Plaza Norte', 'Plaza Sur', 'Explanada central',
    'Jardín académico', 'Punto de apoyo estudiantil'
]

CRITERIA = {
    'classrooms': ['limpieza', 'mobiliario', 'pantalla', 'pizarron', 'bote_basura', 'nivel_uso_bote'],
    'bathrooms': ['limpieza_general', 'estado_sanitarios', 'papel_higienico', 'jabon', 
                  'toallas_papel', 'funcionamiento_llaves', 'botes_basura'],
    'common_areas': ['limpieza_general', 'estado_jardineria', 'mobiliario_exterior', 
                     'botes_basura', 'iluminacion', 'accesibilidad']
}

BOOL_FIELDS = {
    'pantalla', 'bote_basura', 'papel_higienico', 'jabon', 'toallas_papel'
}


def get_db():
    for i in range(10):
        try:
            return mysql.connector.connect(
                host=os.environ.get('DB_HOST', 'db'),
                user=os.environ.get('DB_USER', 'root'),
                password=os.environ.get('DB_PASSWORD', 'rootpass'),
                database=os.environ.get('DB_NAME', 'eduinspect')
            )
        except mysql.connector.Error as e:
            print(f"Intento {i+1}/10 falló: {e}")
            time.sleep(2)
    raise Exception("No se pudo conectar a MySQL")


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        # Verificar sesión (establecida por módulo auth)
        if 'user' not in session:
            return redirect('http://localhost:5000/login')
        # Verificar rol
        if session.get('role') != 'reporter':
            return "Acceso denegado: Solo reporteros", 403
        return f(*args, **kwargs)
    return decorated


@app.route('/')
def index():
    return redirect(url_for('nuevo_reporte'))


@app.route('/nuevo-reporte', methods=['GET', 'POST'])
@login_required
def nuevo_reporte():
    success = None
    error = None
    loc_type = request.form.get('location_type', '') if request.method == 'POST' else ''
    selected_building = request.form.get('building', '') if request.method == 'POST' else ''
    
    if request.method == 'POST':
        reporter_name = request.form.get('reporter_name', '').strip()
        report_date = request.form.get('report_date', '').strip()
        location_type = request.form.get('location_type', '').strip()
        building = request.form.get('building', '').strip()
        room = request.form.get('room', '').strip()
        comments = request.form.get('comments', '').strip()

        if not all([reporter_name, report_date, location_type, building, room]):
            error = "Por favor completa todos los campos requeridos"
        else:
            fields = CRITERIA.get(location_type, [])
            ev = {}
            for f in fields:
                if f in BOOL_FIELDS:
                    ev[f] = bool(request.form.get(f))
                else:
                    try:
                        val = request.form.get(f)
                        ev[f] = int(val) if val else 0
                    except (ValueError, TypeError):
                        ev[f] = 0

            try:
                db = get_db()
                cur = db.cursor()
                cur.execute("""
                    INSERT INTO reports
                    (reporter_name, report_date, location_type, building, room, evaluations, comments, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, 'pending')
                """, (reporter_name, report_date, location_type, building, room, json.dumps(ev), comments))
                db.commit()
                cur.close()
                db.close()
                success = "✓ Reporte enviado correctamente"
                loc_type = ''
                selected_building = ''
            except Exception as e:
                error = f"Error al guardar: {str(e)}"

    spaces = []
    if loc_type == 'classrooms':
        if selected_building and selected_building in SPACES_BY_BUILDING:
            spaces = SPACES_BY_BUILDING[selected_building]
    elif loc_type == 'bathrooms':
        spaces = BATHROOMS
    elif loc_type == 'common_areas':
        spaces = COMMON_AREAS

    criteria = CRITERIA.get(loc_type, [])
    
    return render_template('formulario.html',
        success=success,
        error=error,
        user=session.get('user'),
        buildings=BUILDINGS,
        spaces=spaces,
        criteria=criteria,
        bool_fields=BOOL_FIELDS,
        loc_type=loc_type,
        selected_building=selected_building)


@app.route('/get_spaces')
def get_spaces():
    building = request.args.get('building', '')
    loc_type = request.args.get('loc_type', '')
    
    spaces = []
    if loc_type == 'classrooms' and building in SPACES_BY_BUILDING:
        spaces = SPACES_BY_BUILDING[building]
    elif loc_type == 'bathrooms':
        spaces = BATHROOMS
    elif loc_type == 'common_areas':
        spaces = COMMON_AREAS
    
    return {'spaces': spaces}


@app.route('/logout')
def logout():
    session.clear()
    return redirect('http://localhost:5000/login')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)