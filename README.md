# EduInspect / FaciliTrack

**Sistema de Gestión de Reportes de Mantenimiento Institucional**

---

## Descripción del Proyecto

EduInspect es un sistema web que permite a estudiantes, docentes y personal administrativo reportar incidencias de mantenimiento en las instalaciones educativas. El sistema digitaliza completamente el flujo de trabajo desde la detección de un problema hasta su resolución, proporcionando trazabilidad y métricas para la toma de decisiones.

### ¿Qué problemas resuelve?

- ❌ Pérdida de reportes en papel
- ❌ Falta de seguimiento a incidencias
- ❌ Ausencia de métricas administrativas
- ❌ Desorganización en asignación de tareas

### ¿Qué ofrece?

- ✅ Registro digital de incidencias
- ✅ Seguimiento en tiempo real
- ✅ Dashboards con indicadores clave
- ✅ Roles diferenciados (reportero, admin, técnico)
- ✅ Despliegue con un solo comando

---

##  Infraestructura Cubierta

| Tipo | Cantidad |
|------|----------|
| Salones y espacios académicos | 334 |
| Núcleos sanitarios | 48 |
| Edificios por piso | 48 |
| Áreas comunes | 6 |

**Edificios incluidos:** Bloque_J, Bloque_A1 al A11, Bloque_PG, Laboratorios_Generales, Laboratorio_1 al 4, Centro_Tecnologico, Area_Medios

---

## 🛠️ Tecnologías Utilizadas

| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| Python | 3.11 | Lenguaje backend |
| Flask | 3.0 | Framework web |
| MySQL | 8.0 | Base de datos |
| Redis | 7 | Sesiones compartidas |
| Tailwind CSS | CDN | Estilos y UI |
| Docker | Latest | Contenedores |
| Docker Compose | Latest | Orquestación |

---

## Instalación y Ejecución

### Requisitos Previos

- **Docker Desktop** instalado ([Descargar](https://www.docker.com/products/docker-desktop/))
- **Git** (opcional, para clonar)
- **4GB de RAM** mínimo

### Pasos para ejecutar

#### Opción 1: Clonar desde GitHub

```bash
git clone https://github.com/TU-USUARIO/eduinspect.git
cd eduinspect
docker compose up --build
