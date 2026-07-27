# Sistema CRUD - Lavado de Carros

Sistema de consola en Python para gestionar la base de datos del negocio
de lavado de carros (`BDD_LAVADO_CARROS`), basado en el diagrama ER
proporcionado.

## Estructura del proyecto

```
lavado_carros_crud/
├── database.py          # Clase Database: conexión y ejecución de consultas
├── main.py               # Menú interactivo principal
├── schema.sql             # Script de creación de todas las tablas (MySQL)
├── requirements.txt
└── modules/
    ├── cargo.py           # CRUD de CARGO
    ├── empleado.py        # CRUD de EMPLEADO (FK -> cargo)
    ├── usuario.py         # CRUD de USUARIO (FK -> empleado, rol)
    ├── servicio.py        # CRUD de SERVICIO
    ├── suministro.py      # CRUD de CATEGORIA_SUMINISTRO y SUMINISTRO
    ├── cliente.py         # CRUD de CLIENTE
    └── factura.py         # CRUD de FACTURA y DETALLE_FACTURA (FK -> cliente, empleado, servicio)
```

## 1. Preparar la base de datos

1. Instala MySQL (o usa una instancia existente).
2. Ejecuta el script de esquema:

```bash
mysql -u root -p < schema.sql
```

Esto crea la base `lavado_carros` con todas las tablas del diagrama ER
(rol, cargo, empleado, usuario, auditoria, categoria_suministro,
suministro, servicio, uso_suministro, movimiento_inventario, turno,
cliente, factura, detalle_factura) con sus llaves primarias y foráneas.

## 2. Configurar la conexión

`database.py` lee la configuración desde variables de entorno (con
valores por defecto si no se definen):

| Variable      | Por defecto      |
|---------------|------------------|
| DB_HOST       | localhost        |
| DB_USER       | root             |
| DB_PASSWORD   | (vacío)          |
| DB_NAME       | lavado_carros    |
| DB_PORT       | 3306             |

En Linux/Mac:

```bash
export DB_USER=root
export DB_PASSWORD=tu_password
```

En Windows (PowerShell):

```powershell
$env:DB_USER="root"
$env:DB_PASSWORD="tu_password"
```

## 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

## 4. Ejecutar el sistema

```bash
python main.py
```

## Notas de diseño

- **Manejo de llaves foráneas**: cada módulo que depende de otra
  entidad (por ejemplo `empleado.py` respecto a `cargo`) expone una
  función `seleccionar_x(db)` que lista los registros existentes y
  valida que el ID elegido por el usuario realmente exista antes de
  usarlo como FK. Esto se reutiliza en varios módulos (ej. `usuario.py`
  y `factura.py` reutilizan `seleccionar_empleado`).
- **Validación de entradas**: todas las funciones de menú están
  envueltas en bloques `try/except` en `main.py`, y además cada función
  de los módulos valida individualmente tipos numéricos, campos
  obligatorios y confirma antes de eliminar.
- **Facturación**: `factura.py` recalcula automáticamente
  `subtotal`, `impuesto` (15% configurable) y `total` cada vez que se
  agrega o elimina una línea de `detalle_factura`.
- **Contraseñas**: `usuario.py` nunca guarda el password en texto
  plano; se almacena un hash SHA-256 en `password_hash`.
- El diagrama ER no incluye una entidad `VEHICULO`; por eso no se
  implementó en este CRUD. Si tu versión final de la BD la agrega,
  puedes crear `modules/vehiculo.py` siguiendo el mismo patrón que
  `modules/cliente.py` (FK simple) y añadirla como submenú en `main.py`.
- Entidades como `TURNO`, `MOVIMIENTO_INVENTARIO`, `USO_SUMINISTRO` y
  `AUDITORIA` están en `schema.sql` para mantener la integridad
  completa del diagrama, pero no tienen CRUD propio en el menú porque
  no fueron parte del alcance solicitado; se pueden agregar con el
  mismo patrón de los módulos existentes.
