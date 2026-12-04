# EasyDesk
### Sistema Inteligente de Gestión de Solicitudes

EasyDesk es una aplicación web desarrollada con Django, Django REST Framework y PostgreSQL, que permite gestionar solicitudes de soporte mediante un sistema de usuarios, roles y asignación de responsables. Incorpora inteligencia artificial generativa mediante Google Gemini para analizar las solicitudes y proponer automáticamente su clasificación, prioridad, resumen y recomendación.

## 1. Tecnologías utilizadas

| Tecnología | Utilización |
|---|---|
| Python 3.14 | Lenguaje principal |
| Django 6.1.4 | Framework backend |
| Django REST Framework 3.18.3 | Desarrollo de API REST |
| PostgreSQL 17 | Base de datos relacional |
| Google Gemini | Análisis inteligente de solicitudes |
| Bootstrap 5 | Interfaz y componentes visuales |
| Django Templates | Renderizado del frontend |
| Simple JWT | Autenticación mediante tokens |
| Psycopg 3 | Conexión con PostgreSQL |

## 2. Funcionalidades principales

### Gestión de usuarios
- Registro de nuevos usuarios.
- Inicio y cierre de sesión.
- Autenticación mediante JWT para la API.
- Control de acceso basado en roles: USER y ADMIN.

### Gestión de solicitudes
- Creación, consulta, edición y eliminación de solicitudes.
- Clasificación por categoría, prioridad y estado.
- Asignación y reasignación de responsables por administradores.
- Restricción de acceso según el rol y la propiedad de cada solicitud.

### Inteligencia artificial
La integración con Google Gemini permite:
- Identificar la categoría de cada solicitud.
- Proponer un nivel de prioridad.
- Generar un resumen del problema.
- Recomendar posibles acciones o soluciones.

La aplicación valida la respuesta generada antes de incorporarla a los registros. Si el servicio de IA no está disponible, la solicitud puede guardarse igualmente sin el análisis automático.

### Panel de administración
- Visualización general de solicitudes.
- Seguimiento de estados.
- Consulta de responsables y creadores.
- Gestión de asignaciones y actualización de estados.

## 3. Arquitectura del proyecto

El proyecto utiliza una arquitectura modular basada en aplicaciones Django:

```text
EasyDesk/
│
├── accounts/          # Usuarios, registro y autenticación
│   └── migrations/
│
├── tickets/           # Modelos, API y gestión de solicitudes
│   └── migrations/
│
├── ai_service/        # Integración con Google Gemini
│   └── migrations/
│
├── dashboard/         # Interfaz web y panel de gestión
│   ├── static/
│   ├── templates/
│   └── migrations/
│
├── config/            # Configuración principal de Django
│
├── .env.example       # Plantilla de variables de entorno
├── .gitignore
├── manage.py
└── requirements.txt
```

## 4. Requisitos previos

Antes de instalar el proyecto se necesita:

- Python 3.14 o una versión compatible.
- PostgreSQL instalado y en ejecución.
- Git.
- Una clave de API de Google Gemini.

## 5. Instalación y configuración

### 5.1. Clonar el repositorio

```bash
git clone https://github.com/Steffanoganahl/EasyDesk.git
cd EasyDesk
```

### 5.2. Crear el entorno virtual

```bash
python3 -m venv venv
```

Activar el entorno:

**macOS / Linux**
```bash
source venv/bin/activate
```

**Windows**
```bash
venv\Scripts\activate
```

### 5.3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 5.4. Configurar variables de entorno

Crear el archivo `.env` a partir de la plantilla:

```bash
cp .env.example .env
```

Editar `.env` y configurar los valores correspondientes:

```env
DJANGO_SECRET_KEY=tu_clave_secreta_de_django
GEMINI_API_KEY=tu_clave_de_google_gemini
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
```

La clave de Gemini se puede obtener desde Google AI Studio.

**Importante:** nunca publicar el archivo `.env` ni compartir sus claves. El repositorio incluye `.env.example` como plantilla de configuración.

### 5.5. Configurar PostgreSQL

Crear una base de datos llamada:

```sql
CREATE DATABASE easydesk_db;

Verificar que la configuración de conexión en `config/settings.py` coincida con las credenciales del PostgreSQL local.

### 5.6. Aplicar migraciones

```bash
python manage.py migrate
```

### 5.7. Crear un usuario administrador

```bash
python manage.py createsuperuser
```

Para habilitar también el acceso administrativo al dashboard, establecer el rol `ADMIN` al usuario creado:

```bash
python manage.py shell
```

```python
from accounts.models import User

user = User.objects.get(username="TU_USUARIO")
user.role = "ADMIN"
user.save()
```

### 5.8. Iniciar el servidor

```bash
python manage.py runserver
```

La aplicación estará disponible en:

- Dashboard: http://127.0.0.1:8000/dashboard/
- Administración Django: http://127.0.0.1:8000/admin/

## 6. Endpoints principales de la API

| Método | Endpoint | Funcionalidad |
|---|---|---|
| POST | `/api/auth/register/` | Registro de usuarios |
| POST | `/api/auth/token/` | Obtener tokens JWT |
| POST | `/api/auth/token/refresh/` | Renovar token |
| GET / POST | `/api/tickets/` | Consultar y crear solicitudes |
| GET / PATCH / DELETE | `/api/tickets/{id}/` | Consultar, modificar y eliminar solicitudes |
| POST | `/api/ai/analyze/` | Analizar solicitudes mediante IA |

Los endpoints protegidos requieren autenticación mediante token JWT, salvo el registro y la obtención inicial de tokens.

## 7. Seguridad y control de acceso

EasyDesk incorpora diferentes medidas de seguridad:

- Separación de permisos entre usuarios y administradores.
- Restricción de acceso a solicitudes según su propietario y asignación.
- Validación de datos mediante serializers y formularios.
- Protección de credenciales mediante variables de entorno.
- Autenticación JWT para los endpoints de la API.
- Uso del ORM de Django para interactuar con PostgreSQL.
- Manejo de errores durante la integración con servicios externos.

## 8. Integración de inteligencia artificial

La integración con Google Gemini se realiza desde el backend mediante el módulo `ai_service`.

La IA recibe el título y la descripción de una solicitud y devuelve una respuesta estructurada que Django valida antes de utilizarla.

La inteligencia artificial funciona como un componente de asistencia: sus resultados son sugerencias y no reemplazan las reglas de negocio ni los controles de acceso de la aplicación.

## 9. Consideraciones

- La funcionalidad de análisis inteligente requiere una clave válida de Google Gemini y disponibilidad del servicio externo.
- La aplicación puede registrar solicitudes aunque el análisis de IA falle.
- La base de datos PostgreSQL debe estar disponible para ejecutar el proyecto.
- Las credenciales y configuraciones locales no deben incorporarse al repositorio.

## 10. Repositorio

Código fuente: https://github.com/Steffanoganahl/EasyDesk

**EasyDesk — Proyecto académico de desarrollo de software e integración de inteligencia artificial.**