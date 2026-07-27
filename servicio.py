"""
modules/servicio.py
CRUD para la entidad SERVICIO (no depende de otras FK).
"""


def crear_servicio(db):
    print("\n--- Crear nuevo Servicio ---")
    nombre = input("Nombre del servicio: ").strip()
    if not nombre:
        print("[AVISO] El nombre del servicio es obligatorio.")
        return

    descripcion = input("Descripción (opcional): ").strip()

    try:
        precio = float(input("Precio: ").strip())
    except ValueError:
        print("[ERROR] El precio debe ser un número.")
        return

    duracion_txt = input("Duración estimada en minutos: ").strip()
    try:
        duracion = int(duracion_txt) if duracion_txt else None
    except ValueError:
        print("[ERROR] La duración debe ser un número entero.")
        return

    query = """
        INSERT INTO servicio (nombre_servicio, descripcion, precio, duracion_minutos, estado_activo)
        VALUES (%s, %s, %s, %s, TRUE)
    """
    new_id, _ = db.execute(query, (nombre, descripcion, precio, duracion))
    if new_id:
        print(f"[OK] Servicio creado con id_servicio = {new_id}")


def listar_servicios(db):
    print("\n--- Lista de Servicios ---")
    filas = db.fetch_all("SELECT * FROM servicio ORDER BY id_servicio")
    if not filas:
        print("No hay servicios registrados.")
        return
    for s in filas:
        estado = "Activo" if s["estado_activo"] else "Inactivo"
        print(
            f"[{s['id_servicio']}] {s['nombre_servicio']} - Precio: {s['precio']} "
            f"- Duración: {s['duracion_minutos'] or 's/d'} min - {estado}"
        )


def actualizar_servicio(db):
    listar_servicios(db)
    try:
        id_servicio = int(input("\nID del servicio a actualizar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    actual = db.fetch_one("SELECT * FROM servicio WHERE id_servicio = %s", (id_servicio,))
    if not actual:
        print("[AVISO] No existe un servicio con ese ID.")
        return

    print("Deja el campo vacío para mantener el valor actual.")
    nombre = input(f"Nombre [{actual['nombre_servicio']}]: ").strip() or actual["nombre_servicio"]
    descripcion = input(f"Descripción [{actual['descripcion'] or ''}]: ").strip() or actual["descripcion"]

    precio_txt = input(f"Precio [{actual['precio']}]: ").strip()
    try:
        precio = float(precio_txt) if precio_txt else actual["precio"]
    except ValueError:
        print("[ERROR] El precio debe ser un número. Operación cancelada.")
        return

    activo_txt = input("¿Activo? (s/n) [actual: {}]: ".format(
        "s" if actual["estado_activo"] else "n")).strip().lower()
    estado_activo = actual["estado_activo"] if activo_txt not in ("s", "n") else (activo_txt == "s")

    query = """
        UPDATE servicio
        SET nombre_servicio = %s, descripcion = %s, precio = %s, estado_activo = %s
        WHERE id_servicio = %s
    """
    _, filas = db.execute(query, (nombre, descripcion, precio, estado_activo, id_servicio))
    print("[OK] Servicio actualizado." if filas else "[AVISO] No se realizaron cambios.")


def eliminar_servicio(db):
    listar_servicios(db)
    try:
        id_servicio = int(input("\nID del servicio a eliminar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    confirmacion = input("¿Confirma la eliminación? (s/n): ").strip().lower()
    if confirmacion != "s":
        print("Operación cancelada.")
        return

    _, filas = db.execute("DELETE FROM servicio WHERE id_servicio = %s", (id_servicio,))
    if filas:
        print("[OK] Servicio eliminado.")
    else:
        print(
            "[AVISO] No se pudo eliminar. Verifique que no esté referenciado "
            "en detalle_factura o uso_suministro."
        )


def seleccionar_servicio(db):
    """Helper de FK usado por modules/factura.py al crear un detalle."""
    filas = db.fetch_all(
        "SELECT id_servicio, nombre_servicio, precio FROM servicio "
        "WHERE estado_activo = TRUE ORDER BY id_servicio"
    )
    if not filas:
        print("[AVISO] No hay servicios activos registrados.")
        return None

    print("\nServicios disponibles:")
    for s in filas:
        print(f"  [{s['id_servicio']}] {s['nombre_servicio']} - Precio: {s['precio']}")

    try:
        id_servicio = int(input("Seleccione id_servicio: ").strip())
    except ValueError:
        print("[ERROR] Debe ingresar un número.")
        return None

    seleccionado = next((s for s in filas if s["id_servicio"] == id_servicio), None)
    if not seleccionado:
        print("[ERROR] Ese id_servicio no existe o no está activo.")
        return None
    return seleccionado
