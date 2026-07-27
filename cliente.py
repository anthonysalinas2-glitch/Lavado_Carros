"""
modules/cliente.py
CRUD para la entidad CLIENTE (no depende de otras FK).
"""


def crear_cliente(db):
    print("\n--- Crear nuevo Cliente ---")
    nombre = input("Nombre: ").strip()
    if not nombre:
        print("[AVISO] El nombre es obligatorio.")
        return
    apellido = input("Apellido: ").strip()
    telefono = input("Teléfono: ").strip()
    email = input("Email: ").strip()
    direccion = input("Dirección: ").strip()
    tipo_cliente = input("Tipo de cliente (Regular/VIP/Corporativo): ").strip() or "Regular"

    query = """
        INSERT INTO cliente (nombre, apellido, telefono, email, direccion, tipo_cliente)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    new_id, _ = db.execute(query, (nombre, apellido, telefono, email, direccion, tipo_cliente))
    if new_id:
        print(f"[OK] Cliente creado con id_cliente = {new_id}")


def listar_clientes(db):
    print("\n--- Lista de Clientes ---")
    filas = db.fetch_all("SELECT * FROM cliente ORDER BY id_cliente")
    if not filas:
        print("No hay clientes registrados.")
        return
    for c in filas:
        print(
            f"[{c['id_cliente']}] {c['nombre']} {c['apellido'] or ''} "
            f"- Tel: {c['telefono'] or 's/d'} - Tipo: {c['tipo_cliente'] or 's/d'}"
        )


def actualizar_cliente(db):
    listar_clientes(db)
    try:
        id_cliente = int(input("\nID del cliente a actualizar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    actual = db.fetch_one("SELECT * FROM cliente WHERE id_cliente = %s", (id_cliente,))
    if not actual:
        print("[AVISO] No existe un cliente con ese ID.")
        return

    print("Deja el campo vacío para mantener el valor actual.")
    nombre = input(f"Nombre [{actual['nombre']}]: ").strip() or actual["nombre"]
    apellido = input(f"Apellido [{actual['apellido'] or ''}]: ").strip() or actual["apellido"]
    telefono = input(f"Teléfono [{actual['telefono'] or ''}]: ").strip() or actual["telefono"]
    email = input(f"Email [{actual['email'] or ''}]: ").strip() or actual["email"]
    direccion = input(f"Dirección [{actual['direccion'] or ''}]: ").strip() or actual["direccion"]

    query = """
        UPDATE cliente
        SET nombre = %s, apellido = %s, telefono = %s, email = %s, direccion = %s
        WHERE id_cliente = %s
    """
    params = (nombre, apellido, telefono, email, direccion, id_cliente)
    _, filas = db.execute(query, params)
    print("[OK] Cliente actualizado." if filas else "[AVISO] No se realizaron cambios.")


def eliminar_cliente(db):
    listar_clientes(db)
    try:
        id_cliente = int(input("\nID del cliente a eliminar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    confirmacion = input("¿Confirma la eliminación? (s/n): ").strip().lower()
    if confirmacion != "s":
        print("Operación cancelada.")
        return

    _, filas = db.execute("DELETE FROM cliente WHERE id_cliente = %s", (id_cliente,))
    if filas:
        print("[OK] Cliente eliminado.")
    else:
        print("[AVISO] No se pudo eliminar. Verifique que no tenga facturas asociadas.")


def seleccionar_cliente(db):
    """Helper de FK usado por modules/factura.py."""
    filas = db.fetch_all("SELECT id_cliente, nombre, apellido FROM cliente ORDER BY id_cliente")
    if not filas:
        print("[AVISO] No hay clientes registrados. Debe crear uno primero.")
        return None

    print("\nClientes disponibles:")
    for c in filas:
        print(f"  [{c['id_cliente']}] {c['nombre']} {c['apellido'] or ''}")

    try:
        id_cliente = int(input("Seleccione id_cliente: ").strip())
    except ValueError:
        print("[ERROR] Debe ingresar un número.")
        return None

    if id_cliente not in [c["id_cliente"] for c in filas]:
        print("[ERROR] Ese id_cliente no existe.")
        return None
    return id_cliente
