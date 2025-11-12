# EFIAerolíneas ✈️

Proyecto web en Django que simula el sistema de gestión completo para una aerolínea. Permite administrar vuelos, reservas, boletos, pasajeros, aviones y usuarios mediante interfaz web tradicional y API REST. Incluye funcionalidades de autenticación, arquitectura en capas con Services y Repositories, y documentación automática de API.

## Arquitectura del Proyecto

Este proyecto implementa una **arquitectura en capas** con separación clara de responsabilidades:

- **Modelos**: Definición de entidades y relaciones de datos
- **Repositories**: Capa de acceso a datos (DAL - Data Access Layer) 
- **Services**: Lógica de negocio (BLL - Business Logic Layer)
- **Views**: Controladores para interfaz web y API REST
- **Templates**: Presentación web tradicional

## Estructura del Proyecto

### 1. `aerolinea/` - Aplicación Principal

Encargada de toda la lógica del negocio y manejo de datos de la aerolínea:

#### **Modelos (`models.py`)**
  - `Avion`: Aeronaves con capacidad, filas, columnas y asientos automáticos
  - `Vuelo`: Vuelos con origen, destino, fechas, avión asignado y estados
  - `Asiento`: Asientos de cada avión con numeración, tipo y disponibilidad
  - `Pasajero`: Información completa del pasajero (nombre, documento, contacto)
  - `Reserva`: Vincula pasajero, vuelo y asiento con estados (pendiente/confirmada/cancelada)
  - `Boleto`: Generado automáticamente desde reservas confirmadas con código único

#### **Repositories (`repositories/`)**
Capa de acceso a datos con operaciones CRUD especializadas:
- `AvionRepository`: Operaciones de base de datos para aviones
- `VueloRepository`: Manejo de vuelos con filtros avanzados
- `AsientoRepository`: Gestión de disponibilidad de asientos
- `PasajeroRepository`: CRUD de pasajeros con validaciones
- `ReservaRepository`: Operaciones complejas de reservas
- `BoletoRepository`: Manejo de boletos y códigos únicos

#### **Services (`services/`)**
Lógica de negocio con reglas y validaciones empresariales:
- `AvionService`: Creación de aviones con asientos automáticos
- `VueloService`: Gestión integral de vuelos y disponibilidad
- `AsientoService`: Verificación y actualización de estados de asientos
- `PasajeroService`: Validaciones de datos de pasajeros
- `ReservaService`: Lógica compleja de reservas y cambios de estado
- `BoletoService`: Emisión automática de boletos desde reservas confirmadas

#### **Vistas Web Tradicionales (`views.py`)**
- CRUD completo para todas las entidades
- Vista de historial de reservas por pasajero  
- Lista de pasajeros por vuelo
- Manejo automático de estados de asientos

#### **Formularios (`forms.py`)**
- Formularios personalizados con validaciones client-side y server-side
- Estilos Bootstrap integrados
- Validaciones específicas del negocio

#### **Señales (`signals.py`)**
- Actualización automática del estado de asientos al crear/eliminar reservas
- Generación automática de asientos al crear aviones
- Validaciones de integridad referencial

#### **Admin (`admin.py`)**
- Panel de administración con filtros avanzados
- Búsquedas y visualización personalizada
- Acciones masivas para gestión eficiente

---

### 2. `api/` - API REST

Proporciona endpoints RESTful para integración con aplicaciones externas:

#### **Vistas de API (`views.py`)**
- **UserListCreateView / UserRetrieveUpdateDestroyView**: Gestión de usuarios con autenticación
- **AvionListCreateView / AvionRetrieveUpdateDestroyView**: CRUD completo de aviones con layout de asientos
- **PasajeroViewSet**: ViewSet completo con acción personalizada para obtener reservas por pasajero
- **VueloViewSet**: CRUD con filtros avanzados, verificación de asientos y listado de pasajeros
- **ReservaViewSet**: Gestión completa de reservas con reportes por pasajero
- **BoletoListCreateView**: Listado con filtros y creación desde reservas confirmadas

#### **Serializers (`serializers.py`)**
- Serialización/deserialización de todos los modelos
- Validaciones específicas de API
- Campos calculados y relaciones anidadas
- Soporte para múltiples formatos de entrada

#### **Permisos (`permissions.py`)**
- `TokenPermission`: Sistema de autenticación por tokens personalizados
- Validación contra `settings.VALID_TOKENS`
- Control de acceso granular por endpoint

#### **Mixins (`mixins.py`)**
- `AuthView`: Requiere autenticación para acceso
- `AuthAdminView`: Requiere permisos de administrador  
- `DynamicPermissionViewSetMixin`: Permisos dinámicos por acción en ViewSets

#### **Documentación Automática**
- Integración con `drf-spectacular` para OpenAPI 3.0
- Documentación interactiva en `/api/schema/swagger-ui/`
- Esquemas JSON/YAML en `/api/schema/`
- Descripciones detalladas de endpoints, parámetros y respuestas

#### **Endpoints Principales**
```
GET/POST   /api/users/              - Listar/crear usuarios
GET/PUT/DELETE /api/users/{id}/     - CRUD individual de usuarios

GET/POST   /api/aviones/            - Listar/crear aviones  
GET/PUT/DELETE /api/aviones/{id}/   - CRUD individual con layout de asientos

GET/POST   /api/pasajeros/          - Listar/crear pasajeros
GET        /api/pasajeros/{id}/reservas/ - Todas las reservas del pasajero

GET/POST   /api/vuelos/             - Listar/crear vuelos (con filtros)
GET        /api/vuelos/{id}/asiento_numero={num}/ - Verificar disponibilidad
GET        /api/vuelos/{id}/pasajeros/ - Listar pasajeros del vuelo

GET/POST   /api/reservas/           - Listar/crear reservas
GET        /api/reservas/pasajero/{id}/ - Reservas activas por pasajero

GET/POST   /api/boletos/            - Listar/crear boletos
```

#### **Filtros Disponibles**
- Vuelos: `?origen=Buenos Aires&destino=Madrid&fecha_salida=2025-11-05`
- Boletos: `?codigo_barra=F9E84303`
- Integración con `django-filter` para filtros avanzados

---

### 3. `home/`

Contiene la parte de autenticación de usuarios y vista principal del sitio:

- **Funcionalidades:**
  - `login` de usuarios existentes.
  - `registro` de nuevos usuarios con validación de contraseñas, usuario y email únicos.
  - `logout` para cerrar sesión.
  - Página de inicio (`index.html`).
  - Base HTML común para heredar (`base.html`).

- **Formularios:**
  - `RegisterForm` y `LoginForm`, con validaciones manuales y estilos.

- **Vistas:**
  - Manejo de sesiones (`LoginView`, `LogoutView`).
  - Registro de usuarios con envío de correo electrónico de bienvenida.
  - Vista principal con `HomeView`.

- **Internacionalización (i18n):**

    - El proyecto soporta traducciones multilenguaje utilizando los archivos .po y .mo ubicados en la carpeta locale/.

    - Las traducciones están disponibles para los idiomas Español (es) e Inglés (en).

    - Se utiliza gettext_lazy en los modelos, formularios y vistas para permitir la traducción dinámica de los textos.

    - Django selecciona automáticamente el idioma en base a la configuración del navegador o del archivo settings.py, pero también se puede modificar manualmente usando activate() y deactivate() desde django.utils.translation.

## Tecnologías y Librerías Utilizadas

### **Framework Principal**
- **Django 5.2.3**: Framework web robusto para desarrollo rápido
- **Django REST Framework**: Para construcción de API REST
- **SQLite**: Base de datos por defecto (configurable para PostgreSQL/MySQL)

### **API y Documentación**
- **drf-spectacular**: Generación automática de documentación OpenAPI 3.0
- **django-filter**: Sistema de filtros avanzados para APIs
- **djangorestframework**: Serialización y vistas de API

### **Autenticación y Permisos**
- Sistema de tokens personalizado
- Autenticación basada en sesiones de Django
- Permisos granulares por endpoint y acción

### **Desarrollo y Testing**
- **IPython**: Shell interactivo mejorado para debugging
- **django-simple-history**: Auditoría y historial de cambios (opcional)

### **Requisitos Completos**
```
asgiref==3.8.1
Django==5.2.3
djangorestframework==3.14.0
django-filter==23.3
drf-spectacular==0.27.0
django-simple-history==3.10.1
ipython==9.3.0
sqlparse==0.5.3
```

`markdown

---

## Instalación y Configuración

### **1. Clonar el Repositorio**
```bash
git clone https://github.com/LucianoAven/efiAerolinea.git
cd efiAerolinea
```

### **2. Configurar Entorno Virtual**
```bash
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### **3. Configurar Base de Datos**
```bash
cd efi2025
python manage.py migrate
python manage.py createsuperuser
```

### **4. Ejecutar el Servidor**
```bash
python manage.py runserver
```

### **5. Acceder a las Interfaces**
- **Aplicación Web**: http://127.0.0.1:8000/
- **API REST**: http://127.0.0.1:8000/api/
- **Documentación API**: http://127.0.0.1:8000/api/schema/swagger-ui/
- **Admin Django**: http://127.0.0.1:8000/admin/

---

## Configuración de API

### **Autenticación por Token**
Para acceder a los endpoints de API, configura el token en `settings.py`:

```python
VALID_TOKENS = [
  'token-valido-1234',
]
```

### **Uso de la API**
```bash
# Obtener lista de vuelos
curl -H "Authorization: Bearer token-valido-1234" \
     http://127.0.0.1:8000/api/vuelos/

# Crear una reserva
curl -X POST -H "Authorization: Bearer token-valido-1234" \
     -H "Content-Type: application/json" \
     -d '{"vuelo_id": 1, "pasajero_id": 1, "asiento_id": 5}' \
     http://127.0.0.1:8000/api/reservas/

# Emitir boleto desde reserva confirmada
curl -X POST -H "Authorization: Bearer token-valido-1234" \
     -H "Content-Type: application/json" \
     -d '{"reserva_id": 1}' \
     http://127.0.0.1:8000/api/boletos/
```

---

## Arquitectura de Datos

### **Flujo de Negocio**
1. **Avión** → Se crean **Asientos** automáticamente
2. **Pasajero** + **Vuelo** + **Asiento** → **Reserva** (pendiente)
3. **Reserva** (confirmada) → **Boleto** (automático)

### **Estados de Entidades**
- **Asientos**: `disponible` | `ocupado` | `mantenimiento`
- **Reservas**: `pendiente` | `confirmada` | `cancelada`  
- **Vuelos**: `programado` | `en_vuelo` | `completado` | `cancelado`

### **Reglas de Negocio**
- Un asiento solo puede tener una reserva activa por vuelo
- Los boletos solo se emiten desde reservas confirmadas
- Los asientos cambian automáticamente de estado con las reservas
- Validaciones de integridad en Services y Repositories

---

## Testing y Desarrollo

### **Datos de Prueba**
```bash
python manage.py shell
from aerolinea.services.avion import AvionService
from aerolinea.services.vuelo import VueloService

# Crear avión de prueba
avion = AvionService.crear_avion("Boeing 737", 180, 30, 6)

# Crear vuelo de prueba  
vuelo = VueloService.crear_vuelo(
    avion=avion,
    origen="Buenos Aires",
    destino="Madrid", 
    fecha_salida="2025-12-01",
    hora_salida="14:30"
)
```

### **API Testing**
Utiliza la documentación interactiva en `/api/schema/swagger-ui/` para:
- Probar endpoints directamente desde el navegador
- Generar código de ejemplo en múltiples lenguajes
- Validar esquemas de request/response
- Verificar autenticación y permisos

---

## Características Destacadas

### **Arquitectura Modular**
- **Separación de responsabilidades** con capas bien definidas
- **Repositories** para acceso a datos especializado
- **Services** con lógica de negocio compleja
- **API REST** completamente documentada

### **Automatizaciones**
- Creación automática de asientos al crear aviones
- Actualización de estados de asientos con señales
- Generación automática de códigos de boleto únicos
- Validaciones de integridad en toda la aplicación

### **Funcionalidades Avanzadas**
- Filtros dinámicos en API con `django-filter`
- Documentación interactiva con Swagger/OpenAPI 3.0
- Sistema de permisos granular por endpoint
- Soporte para internacionalización (i18n)
- Historial de cambios con `django-simple-history`
