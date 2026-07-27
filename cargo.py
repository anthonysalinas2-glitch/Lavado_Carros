"""
modules/cargo.py
CRUD para la entidad CARGO.
No depende de ninguna FK, por lo que sirve como base para las demás
entidades (EMPLEADO la referencia).
"""


def crear_cargo(db):
    print("\n--- Crear nuevo Cargo ---")
    nombre = input("Nombre del cargo: ").strip()
    if not nombre:
        print("[AVISO] El nombre del cargo es obligatorio.")
        return

    descripcion = input("Descripción (opcional): ").strip()

    try:
        salario_base = float(input("Salario base: ").strip())
    except ValueError:
        print("[ERROR] El salario base debe ser un número.")
        return

    query = """
        INSERT INTO cargo (nombre_cargo, descripcion, salario_base)
        VALUES (%s, %s, %s)
    """
    new_id, _ = db.execute(query, (nombre, descripcion, salario_base))
    if new_id:
        print(f"[OK] Cargo creado con id_cargo = {new_id}")


def listar_cargos(db):
    print("\n--- Lista de Cargos ---")
    filas = db.fetch_all("SELECT * FROM cargo ORDER BY id_cargo")
    if not filas:
        print("No hay cargos registrados.")
        return
    for c in filas:
        print(
            f"[{c['id_cargo']}] {c['nombre_cargo']} "
            f"- Salario base: {c['salario_base']} "
            f"- {c['descripcion'] or 's/d'}"
        )


def actualizar_cargo(db):
    listar_cargos(db)
    try:
        id_cargo = int(input("\nID del cargo a actualizar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    actual = db.fetch_one("SELECT * FROM cargo WHERE id_cargo = %s", (id_cargo,))
    if not actual:
        print("[AVISO] No existe un cargo con ese ID.")
        return

    print("Deja el campo vacío para mantener el valor actual.")
    nombre = input(f"Nombre [{actual['nombre_cargo']}]: ").strip() or actual["nombre_cargo"]
    descripcion = input(f"Descripción [{actual['descripcion'] or ''}]: ").strip() or actual["descripcion"]
    salario_txt = input(f"Salario base [{actual['salario_base']}]: ").strip()

    try:
        salario_base = float(salario_txt) if salario_txt else actual["salario_base"]
    except ValueError:
        print("[ERROR] El salario base debe ser un número. Operación cancelada.")
        return

    query = """
        UPDATE cargo
        SET nombre_cargo = %s, descripcion = %s, salario_base = %s
        WHERE id_cargo = %s
    """
    _, filas = db.execute(query, (nombre, descripcion, salario_base, id_cargo))
    print("[OK] Cargo actualizado." if filas else "[AVISO] No se realizaron cambios.")


def eliminar_cargo(db):
    listar_cargos(db)
    try:
        id_cargo = int(input("\nID del cargo a eliminar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    confirmacion = input("¿Confirma la eliminación? (s/n): ").strip().lower()
    if confirmacion != "s":
        print("Operación cancelada.")
        return

    _, filas = db.execute("DELETE FROM cargo WHERE id_cargo = %s", (id_cargo,))
    if filas:
        print("[OK] Cargo eliminado.")
    else:
        print(
            "[AVISO] No se pudo eliminar. Verifique que el ID exista y que "
            "no tenga empleados asociados (restricción de llave foránea)."
        )


def seleccionar_cargo(db):
    """
    Helper de FK: muestra los cargos disponibles y devuelve el id_cargo
    elegido por el usuario, o None si cancela / no hay datos.
    Usado por modules/empleado.py al crear o actualizar un empleado.
    """
    filas = db.fetch_all("SELECT id_cargo, nombre_cargo FROM cargo ORDER BY id_cargo")
    if not filas:
        print("[AVISO] No hay cargos registrados. Debe crear uno primero.")
        return None

    print("\nCargos disponibles:")
    for c in filas:
        print(f"  [{c['id_cargo']}] {c['nombre_cargo']}")

    try:
        id_cargo = int(input("Seleccione id_cargo: ").strip())
    except ValueError:
        print("[ERROR] Debe ingresar un número.")
        return None

    if id_cargo not in [c["id_cargo"] for c in filas]:
        print("[ERROR] Ese id_cargo no existe.")
        return None
    return id_cargo
