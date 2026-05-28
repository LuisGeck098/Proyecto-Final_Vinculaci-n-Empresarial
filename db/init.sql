CREATE DATABASE IF NOT EXISTS eduinspect;
USE eduinspect;

CREATE TABLE IF NOT EXISTS reports (
  id            BIGINT(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  reporter_name VARCHAR(50)         NOT NULL,
  report_date   DATE                NOT NULL,
  location_type ENUM('classrooms','bathrooms','common_areas') NOT NULL,
  building      VARCHAR(50)         NOT NULL,
  room          VARCHAR(50)         NOT NULL,
  evaluations   JSON,
  comments      TEXT,
  status        ENUM('pending','attended') NOT NULL DEFAULT 'pending',
  attended_by   VARCHAR(100),
  attended_at   DATETIME,
  attendance_notes TEXT,
  created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS users (
  id       INT UNSIGNED NOT NULL AUTO_INCREMENT,
  username VARCHAR(50)  NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL,
  role     ENUM('reporter','admin','technician') NOT NULL DEFAULT 'reporter',
  full_name VARCHAR(100),
  PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO users (username, password, role, full_name) VALUES
  ('reportante1', 'pass123', 'reporter',   'Reportante Demo'),
  ('admin1',      'pass123', 'admin',       'Administrador Demo'),
  ('tecnico1',    'pass123', 'technician',  'Técnico Demo');

INSERT INTO reports (reporter_name, report_date, location_type, building, room, evaluations, comments, status, attended_by, attended_at, attendance_notes) VALUES
  ('Carlos Mendoza', '2024-10-24', 'classrooms', 'Bloque_A1', 'B1-005',
   '{"limpieza":2,"mobiliario":4,"pantalla":true,"pizarron":true,"bote_basura":false}',
   'El piso necesita limpieza urgente, bote lleno.', 'attended',
   'Técnico García', '2024-10-25 10:00:00', 'Se limpió el aula y se reemplazó bote de basura.'),
  ('Laura Vázquez', '2024-10-23', 'bathrooms', 'Edificio_Academico', 'Zona Académica PB',
   '{"limpieza_general":1,"estado_sanitarios":3,"papel_higienico":false,"jabon":false,"funcionamiento_llaves":3}',
   'Falta papel, jabón y 3 llaves están en mal estado.', 'pending', NULL, NULL, NULL),
  ('Roberto Bravo', '2024-10-23', 'common_areas', 'Centro_Integral', 'Plaza Norte',
   '{"limpieza_general":3,"estado_jardineria":5,"mobiliario_exterior":4,"iluminacion":true,"accesibilidad":true}',
   'Buen estado general, solo limpiar bancas.', 'attended',
   'Técnico López', '2024-10-24 09:30:00', 'Bancas limpias y revisadas.'),
  ('María Ramos', '2024-10-22', 'classrooms', 'Edificio_Academico', 'Lab Idiomas',
   '{"limpieza":2,"mobiliario":2,"pantalla":true,"pizarron":false,"bote_basura":false}',
   'Equipo dañado, mesa rota y pizarrón ilegible.', 'pending', NULL, NULL, NULL),
  ('Ana Torres', '2024-10-21', 'bathrooms', 'Centro_Documental', 'Laboratorio 1',
   '{"limpieza_general":2,"estado_sanitarios":2,"papel_higienico":false,"jabon":true,"funcionamiento_llaves":1}',
   'Sanitario en malas condiciones, requiere atención urgente.', 'pending', NULL, NULL, NULL);
