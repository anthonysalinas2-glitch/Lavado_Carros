"""
modules/empleado.py
CRUD para la entidad EMPLEADO.
Depende de CARGO (FK id_cargo) -> usa cargo.seleccionar_cargo() para
garantizar que la FK siempre apunte a un registro existente.
"""

from datetime import datetime

from cargo import seleccionar_cargo


def crear_empleado(db):
    print("\n--- Crear nuevo Empleado ---")
    nombre = input("Nombre: ").strip()
    apellido = input("Apellido: ").strip()
    if not nombre or not apellido:
        print("[AVISO] Nombre y apellido son obligatorios.")
        return

    identidad = input("Número de identidad: ").strip()
    telefono = input("Teléfono: ").strip()
    email = input("Email: ").strip()

    fecha_txt = input("Fecha de contratación (YYYY-MM-DD) [hoy]: ").strip()
    try:
        fecha_contratacion = (
            datetime.strptime(fecha_txt, "%Y-%m-%d").date()
            if fecha_txt
            else datetime.today().date()
        )
    except ValueError:
        print("[ERROR] Formato de fecha inválido. Use YYYY-MM-DD.")
        return

    try:
        salario = float(input("Salario: ").strip())
    except ValueError:
        print("[ERROR] El salario debe ser un número.")
        return

    # --- Manejo de FK: id_cargo debe existir en la tabla cargo ---
    id_cargo = seleccionar_cargo(db)
    if id_cargo is None:
        print("[AVISO] Operación cancelada: se requiere un cargo válido.")
        return

    query = """
        INSERT INTO empleado
            (nombre, apellido, identidad, telefono, email,
             fecha_contratacion, salario, estado, id_cargo)
        VALUES (%s, %s, %s, %s, %s, %s, %s, 'ACTIVO', %s)
    """
    params = (nombre, apellido, identidad, telefono, email,
              fecha_contratacion, salario, id_cargo)
    new_id, _ = db.execute(query, params)
    if new_id:
        print(f"[OK] Empleado creado con id_empleado = {new_id}")


def listar_empleados(db):
    print("\n--- Lista de Empleados ---")
    query = """
        SELECT e.id_empleado, e.nombre, e.apellido, e.telefono, e.email,
               e.salario, e.estado, c.nombre_cargo
        FROM empleado e
        JOIN cargo c ON e.id_cargo = c.id_cargo
        ORDER BY e.id_empleado
    """
    filas = db.fetch_all(query)
    if not filas:
        print("No hay empleados registrados.")
        return
    for e in filas:
        print(
            f"[{e['id_empleado']}] {e['nombre']} {e['apellido']} "
            f"- Cargo: {e['nombre_cargo']} - Salario: {e['salario']} "
            f"- Estado: {e['estado']}"
        )


def actualizar_empleado(db):
    listar_empleados(db)
    try:
        id_empleado = int(input("\nID del empleado a actualizar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    actual = db.fetch_one(
        "SELECT * FROM empleado WHERE id_empleado = %s", (id_empleado,)
    )
    if not actual:
        print("[AVISO] No existe un empleado con ese ID.")
        return

    print("Deja el campo vacío para mantener el valor actual.")
    nombre = input(f"Nombre [{actual['nombre']}]: ").strip() or actual["nombre"]
    apellido = input(f"Apellido [{actual['apellido']}]: ").strip() or actual["apellido"]
    telefono = input(f"Teléfono [{actual['telefono'] or ''}]: ").strip() or actual["telefono"]
    email = input(f"Email [{actual['email'] or ''}]: ").strip() or actual["email"]

    salario_txt = input(f"Salario [{actual['salario']}]: ").strip()
    try:
        salario = float(salario_txt) if salario_txt else actual["salario"]
    except ValueError:
        print("[ERROR] El salario debe ser un número. Operación cancelada.")
        return

    estado = input(f"Estado [{actual['estado']}]: ").strip() or actual["estado"]

    cambiar_cargo = input("¿Desea cambiar el cargo asignado? (s/n): ").strip().lower()
    id_cargo = actual["id_cargo"]
    if cambiar_cargo == "s":
        nuevo_cargo = seleccionar_cargo(db)
        if nuevo_cargo is not None:
            id_cargo = nuevo_cargo

    query = """
        UPDATE empleado
        SET nombre = %s, apellido = %s, telefono = %s, email = %s,
            salario = %s, estado = %s, id_cargo = %s
        WHERE id_empleado = %s
    """
    params = (nombre, apellido, telefono, email, salario, estado, id_cargo, id_empleado)
    _, filas = db.execute(query, params)
    print("[OK] Empleado actualizado." if filas else "[AVISO] No se realizaron cambios.")


def eliminar_empleado(db):
    listar_empleados(db)
    try:
        id_empleado = int(input("\nID del empleado a eliminar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    confirmacion = input("¿Confirma la eliminación? (s/n): ").strip().lower()
    if confirmacion != "s":
        print("Operación cancelada.")
        return

    _, filas = db.execute("DELETE FROM empleado WHERE id_empleado = %s", (id_empleado,))
    if filas:
        print("[OK] Empleado eliminado.")
    else:
        print(
            "[AVISO] No se pudo eliminar. Verifique que el ID exista y que "
            "no tenga usuario, turnos o facturas asociadas."
        )


def seleccionar_empleado(db):
    """
    Helper de FK: muestra los empleados disponibles y devuelve el
    id_empleado elegido. Usado por usuario.py y factura.py.
    """
    filas = db.fetch_all(
        "SELECT id_empleado, nombre, apellido FROM empleado ORDER BY id_empleado"
    )
    if not filas:
        print("[AVISO] No hay empleados registrados. Debe crear uno primero.")
        return None

    print("\nEmpleados disponibles:")
    for e in filas:
        print(f"  [{e['id_empleado']}] {e['nombre']} {e['apellido']}")

    try:
        id_empleado = int(input("Seleccione id_empleado: ").strip())
    except ValueError:
        print("[ERROR] Debe ingresar un número.")
        return None

    if id_empleado not in [e["id_empleado"] for e in filas]:
        print("[ERROR] Ese id_empleado no existe.")
        return None
    return id_empleado
