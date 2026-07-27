from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from database import Database

app = Flask(__name__)
app.secret_key = "lavado123"

db = Database()

ENTITY_CONFIG = {
    "clientes": {
        "title": "Clientes",
        "table": "cliente",
        "columns": [
            ("id_cliente", "ID"),
            ("nombre", "Nombre"),
            ("apellido", "Apellido"),
            ("telefono", "Teléfono"),
            ("email", "Email"),
            ("direccion", "Dirección"),
            ("tipo_cliente", "Tipo"),
        ],
        "form_fields": [
            ("nombre", "Nombre", "text"),
            ("apellido", "Apellido", "text"),
            ("telefono", "Teléfono", "text"),
            ("email", "Email", "email"),
            ("direccion", "Dirección", "text"),
            ("tipo_cliente", "Tipo de cliente", "select", ["Regular", "VIP", "Corporativo"]),
        ],
    },
    "cargos": {
        "title": "Cargos",
        "table": "cargo",
        "columns": [
            ("id_cargo", "ID"),
            ("nombre_cargo", "Cargo"),
            ("salario_base", "Salario base"),
            ("descripcion", "Descripción"),
        ],
        "form_fields": [
            ("nombre_cargo", "Nombre del cargo", "text"),
            ("descripcion", "Descripción", "textarea"),
            ("salario_base", "Salario base", "number"),
        ],
    },
    "servicios": {
        "title": "Servicios",
        "table": "servicio",
        "columns": [
            ("id_servicio", "ID"),
            ("nombre_servicio", "Servicio"),
            ("descripcion", "Descripción"),
            ("precio", "Precio"),
            ("duracion_minutos", "Duración (min)"),
            ("estado_activo", "Activo"),
        ],
        "form_fields": [
            ("nombre_servicio", "Nombre del servicio", "text"),
            ("descripcion", "Descripción", "textarea"),
            ("precio", "Precio", "number"),
            ("duracion_minutos", "Duración (min)", "number"),
            ("estado_activo", "Activo", "checkbox"),
        ],
    },
    "categorias": {
        "title": "Categorías de Suministros",
        "table": "categoria_suministro",
        "columns": [
            ("id_categoria", "ID"),
            ("nombre_categoria", "Categoría"),
            ("descripcion", "Descripción"),
        ],
        "form_fields": [
            ("nombre_categoria", "Nombre de la categoría", "text"),
            ("descripcion", "Descripción", "textarea"),
        ],
    },
}


def get_counts():
    return {
        "Clientes": db.fetch_one("SELECT COUNT(*) AS total FROM cliente")["total"],
        "Empleados": db.fetch_one("SELECT COUNT(*) AS total FROM empleado")["total"],
        "Servicios": db.fetch_one("SELECT COUNT(*) AS total FROM servicio")["total"],
        "Facturas": db.fetch_one("SELECT COUNT(*) AS total FROM factura")["total"],
        "Suministros": db.fetch_one("SELECT COUNT(*) AS total FROM suministro")["total"],
        "Usuarios": db.fetch_one("SELECT COUNT(*) AS total FROM usuario")["total"],
        "Cargos": db.fetch_one("SELECT COUNT(*) AS total FROM cargo")["total"],
    }


@app.route("/")
def dashboard():
    stats = get_counts()
    latest_facturas = db.fetch_all(
        "SELECT f.id_factura, f.numero_factura, f.fecha, f.total, c.nombre AS cliente, e.nombre AS empleado FROM factura f JOIN cliente c ON f.id_cliente = c.id_cliente JOIN empleado e ON f.id_empleado = e.id_empleado ORDER BY f.fecha DESC LIMIT 5"
    )
    return render_template("dashboard.html", stats=stats, latest_facturas=latest_facturas)


@app.route("/<entity>/")
def list_entity(entity):
    if entity not in ENTITY_CONFIG and entity != "suministros" and entity != "usuarios" and entity != "empleados":
        return redirect(url_for("dashboard"))

    if entity in ENTITY_CONFIG:
        config = ENTITY_CONFIG[entity]
        rows = db.fetch_all(f"SELECT * FROM {config['table']} ORDER BY {config['columns'][0][0]}")
        return render_template("list.html", entity=entity, config=config, rows=rows)

    if entity == "suministros":
        rows = db.fetch_all(
            "SELECT s.id_suministro, s.nombre, s.descripcion, s.unidad_medida, s.stock_actual, s.stock_minimo, s.precio_unitario, c.nombre_categoria FROM suministro s JOIN categoria_suministro c ON s.id_categoria = c.id_categoria ORDER BY s.id_suministro"
        )
        return render_template("list.html", entity=entity, config={
            "title": "Suministros",
            "columns": [
                ("id_suministro", "ID"),
                ("nombre", "Nombre"),
                ("descripcion", "Descripción"),
                ("unidad_medida", "Unidad"),
                ("stock_actual", "Stock"),
                ("stock_minimo", "Stock mínimo"),
                ("precio_unitario", "Precio unitario"),
                ("nombre_categoria", "Categoría"),
            ],
        }, rows=rows)

    if entity == "empleados":
        rows = db.fetch_all(
            "SELECT e.id_empleado, e.nombre, e.apellido, e.identidad, e.telefono, e.email, e.salario, e.estado, c.nombre_cargo FROM empleado e JOIN cargo c ON e.id_cargo = c.id_cargo ORDER BY e.id_empleado"
        )
        return render_template("list.html", entity=entity, config={
            "title": "Empleados",
            "columns": [
                ("id_empleado", "ID"),
                ("nombre", "Nombre"),
                ("apellido", "Apellido"),
                ("identidad", "Identidad"),
                ("telefono", "Teléfono"),
                ("email", "Email"),
                ("salario", "Salario"),
                ("estado", "Estado"),
                ("nombre_cargo", "Cargo"),
            ],
        }, rows=rows)

    if entity == "usuarios":
        rows = db.fetch_all(
            "SELECT u.id_usuario, u.username, r.nombre_rol, CONCAT(e.nombre, ' ', e.apellido) AS empleado, u.estado_activo FROM usuario u JOIN rol r ON u.id_rol = r.id_rol JOIN empleado e ON u.id_empleado = e.id_empleado ORDER BY u.id_usuario"
        )
        return render_template("list.html", entity=entity, config={
            "title": "Usuarios",
            "columns": [
                ("id_usuario", "ID"),
                ("username", "Usuario"),
                ("nombre_rol", "Rol"),
                ("empleado", "Empleado"),
                ("estado_activo", "Activo"),
            ],
        }, rows=rows)


@app.route("/<entity>/new/", methods=["GET", "POST"])
def create_entity(entity):
    if entity not in ENTITY_CONFIG and entity != "suministros" and entity != "empleados" and entity != "usuarios" and entity != "facturas":
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        if entity in ENTITY_CONFIG:
            config = ENTITY_CONFIG[entity]
            data = request.form.to_dict()
            fields = [field[0] for field in config["form_fields"]]
            values = [data.get(field, "") for field in fields]
            if entity == "clientes":
                db.execute(
                    "INSERT INTO cliente (nombre, apellido, telefono, email, direccion, tipo_cliente) VALUES (%s, %s, %s, %s, %s, %s)",
                    values,
                )
            elif entity == "cargos":
                db.execute(
                    "INSERT INTO cargo (nombre_cargo, descripcion, salario_base) VALUES (%s, %s, %s)",
                    values,
                )
            elif entity == "servicios":
                db.execute(
                    "INSERT INTO servicio (nombre_servicio, descripcion, precio, duracion_minutos, estado_activo) VALUES (%s, %s, %s, %s, %s)",
                    values,
                )
            elif entity == "categorias":
                db.execute(
                    "INSERT INTO categoria_suministro (nombre_categoria, descripcion) VALUES (%s, %s)",
                    values,
                )
            flash(f"{ENTITY_CONFIG[entity]['title']} creada correctamente.", "success")
            return redirect(url_for("list_entity", entity=entity))

        if entity == "suministros":
            form = request.form
            db.execute(
                "INSERT INTO suministro (nombre, descripcion, unidad_medida, stock_actual, stock_minimo, precio_unitario, id_categoria) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (
                    form["nombre"],
                    form["descripcion"],
                    form["unidad_medida"],
                    form["stock_actual"],
                    form["stock_minimo"],
                    form["precio_unitario"],
                    form["id_categoria"],
                ),
            )
            flash("Suministro creado correctamente.", "success")
            return redirect(url_for("list_entity", entity=entity))

        if entity == "empleados":
            form = request.form
            db.execute(
                "INSERT INTO empleado (nombre, apellido, identidad, telefono, email, fecha_contratacion, salario, estado, id_cargo) VALUES (%s, %s, %s, %s, %s, CURDATE(), %s, 'ACTIVO', %s)",
                (
                    form["nombre"],
                    form["apellido"],
                    form["identidad"],
                    form["telefono"],
                    form["email"],
                    form["salario"],
                    form["id_cargo"],
                ),
            )
            flash("Empleado creado correctamente.", "success")
            return redirect(url_for("list_entity", entity=entity))

        if entity == "usuarios":
            form = request.form
            role = form["rol"].upper().strip()
            existing = db.fetch_one("SELECT id_rol FROM rol WHERE nombre_rol = %s", (role,))
            if existing:
                role_id = existing["id_rol"]
            else:
                role_id, _ = db.execute("INSERT INTO rol (nombre_rol, permisos, descripcion) VALUES (%s, %s, %s)", (role, "", ""))
            db.execute(
                "INSERT INTO usuario (username, password_hash, estado_activo, id_rol, id_empleado) VALUES (%s, SHA2(%s, 256), TRUE, %s, %s)",
                (form["username"], form["password"], role_id, form["id_empleado"]),
            )
            flash("Usuario creado correctamente.", "success")
            return redirect(url_for("list_entity", entity=entity))

        if entity == "facturas":
            form = request.form
            service_ids = request.form.getlist("service_id[]")
            quantities = request.form.getlist("quantity[]")
            if not any(service_ids):
                flash("Debe agregar al menos un servicio a la factura.", "warning")
                return redirect(url_for("create_entity", entity=entity))
            invoice_id, _ = db.execute(
                "INSERT INTO factura (numero_factura, subtotal, impuesto, total, metodo_pago, estado, id_cliente, id_empleado) VALUES (%s, 0, 0, 0, %s, 'PENDIENTE', %s, %s)",
                (form["numero_factura"], form["metodo_pago"], form["id_cliente"], form["id_empleado"]),
            )
            subtotal = 0
            for service_id, quantity in zip(service_ids, quantities):
                if not service_id or not quantity:
                    continue
                service = db.fetch_one("SELECT precio FROM servicio WHERE id_servicio = %s", (service_id,))
                if not service:
                    continue
                amount = float(service["precio"]) * int(quantity)
                subtotal += amount
                db.execute(
                    "INSERT INTO detalle_factura (id_factura, id_servicio, cantidad, precio_unitario, subtotal) VALUES (%s, %s, %s, %s, %s)",
                    (invoice_id, service_id, quantity, service["precio"], amount),
                )
            impuesto = round(subtotal * 0.15, 2)
            total = round(subtotal + impuesto, 2)
            db.execute(
                "UPDATE factura SET subtotal = %s, impuesto = %s, total = %s WHERE id_factura = %s",
                (subtotal, impuesto, total, invoice_id),
            )
            flash("Factura creada correctamente.", "success")
            return redirect(url_for("list_entity", entity=entity))

    if entity in ENTITY_CONFIG:
        config = ENTITY_CONFIG[entity]
        return render_template("form.html", entity=entity, config=config, action="Crear")

    if entity == "suministros":
        categorias = db.fetch_all("SELECT id_categoria, nombre_categoria FROM categoria_suministro ORDER BY id_categoria")
        return render_template("form.html", entity=entity, config={
            "title": "Suministro",
            "form_fields": [
                ("nombre", "Nombre", "text"),
                ("descripcion", "Descripción", "textarea"),
                ("unidad_medida", "Unidad de medida", "text"),
                ("stock_actual", "Stock actual", "number"),
                ("stock_minimo", "Stock mínimo", "number"),
                ("precio_unitario", "Precio unitario", "number"),
                ("id_categoria", "Categoría", "select", categorias),
            ],
        }, action="Crear")

    if entity == "empleados":
        cargos = db.fetch_all("SELECT id_cargo, nombre_cargo FROM cargo ORDER BY id_cargo")
        return render_template("form.html", entity=entity, config={
            "title": "Empleado",
            "form_fields": [
                ("nombre", "Nombre", "text"),
                ("apellido", "Apellido", "text"),
                ("identidad", "Identidad", "text"),
                ("telefono", "Teléfono", "text"),
                ("email", "Email", "email"),
                ("salario", "Salario", "number"),
                ("id_cargo", "Cargo", "select", cargos),
            ],
        }, action="Crear")

    if entity == "usuarios":
        empleados = db.fetch_all("SELECT id_empleado, nombre, apellido FROM empleado ORDER BY id_empleado")
        return render_template("form.html", entity=entity, config={
            "title": "Usuario",
            "form_fields": [
                ("username", "Usuario", "text"),
                ("password", "Password", "password"),
                ("id_empleado", "Empleado", "select", empleados),
                ("rol", "Rol", "text"),
            ],
        }, action="Crear")

    if entity == "facturas":
        clientes = db.fetch_all("SELECT id_cliente, nombre, apellido FROM cliente ORDER BY id_cliente")
        empleados = db.fetch_all("SELECT id_empleado, nombre, apellido FROM empleado ORDER BY id_empleado")
        servicios = db.fetch_all("SELECT id_servicio, nombre_servicio, precio FROM servicio WHERE estado_activo = TRUE ORDER BY id_servicio")
        return render_template("invoice.html", clientes=clientes, empleados=empleados, servicios=servicios, now=datetime.now())

@app.route("/<entity>/<int:item_id>/delete/", methods=["POST"])
def delete_entity(entity, item_id):
    if entity == "clientes":
        db.execute("DELETE FROM cliente WHERE id_cliente = %s", (item_id,))
    elif entity == "cargos":
        db.execute("DELETE FROM cargo WHERE id_cargo = %s", (item_id,))
    elif entity == "servicios":
        db.execute("DELETE FROM servicio WHERE id_servicio = %s", (item_id,))
    elif entity == "categorias":
        db.execute("DELETE FROM categoria_suministro WHERE id_categoria = %s", (item_id,))
    elif entity == "suministros":
        db.execute("DELETE FROM suministro WHERE id_suministro = %s", (item_id,))
    elif entity == "empleados":
        db.execute("DELETE FROM empleado WHERE id_empleado = %s", (item_id,))
    elif entity == "usuarios":
        db.execute("DELETE FROM usuario WHERE id_usuario = %s", (item_id,))
    elif entity == "facturas":
        db.execute("DELETE FROM factura WHERE id_factura = %s", (item_id,))
    flash("Elemento eliminado correctamente.", "success")
    return redirect(url_for("list_entity", entity=entity))


@app.route("/facturas/<int:invoice_id>/")
def invoice_detail(invoice_id):
    invoice = db.fetch_one("SELECT f.*, c.nombre AS cliente_nombre, e.nombre AS empleado_nombre FROM factura f JOIN cliente c ON f.id_cliente = c.id_cliente JOIN empleado e ON f.id_empleado = e.id_empleado WHERE f.id_factura = %s", (invoice_id,))
    detalles = db.fetch_all("SELECT d.id_detalle, s.nombre_servicio, d.cantidad, d.precio_unitario, d.subtotal FROM detalle_factura d JOIN servicio s ON d.id_servicio = s.id_servicio WHERE d.id_factura = %s", (invoice_id,))
    return render_template("invoice_detail.html", invoice=invoice, detalles=detalles)


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
