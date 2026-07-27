"""
modules/usuario.py
CRUD para la entidad USUARIO.
Depende de EMPLEADO (FK id_empleado) y de ROL (FK id_rol).
Usa hashlib para no almacenar contraseñas en texto plano.
"""

import hashlib

from empleado import seleccionar_empleado

ROLES_VALIDOS = ["ADMIN", "RECEPCIONISTA", "OPERARIO", "SUPERVISOR"]


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def _seleccionar_o_crear_rol(db):
    """
    Maneja la FK id_rol: si el rol ya existe en la tabla rol lo reutiliza,
    si no, lo crea. Evita que el usuario tenga que salir del flujo actual.
    """
    filas = db.fetch_all("SELECT id_rol, nombre_rol FROM rol ORDER BY id_rol")
    if filas:
        print("\nRoles disponibles:")
        for r in filas:
            print(f"  [{r['id_rol']}] {r['nombre_rol']}")
        seleccion = input("Seleccione id_rol o escriba 'nuevo' para crear uno: ").strip()
    else:
        print("[AVISO] No hay roles registrados todavía.")
        seleccion = "nuevo"

    if seleccion.lower() == "nuevo":
        nombre_rol = input(f"Nombre del nuevo rol {ROLES_VALIDOS}: ").strip().upper()
        if not nombre_rol:
            print("[ERROR] El nombre del rol es obligatorio.")
            return None
        new_id, _ = db.execute(
            "INSERT INTO rol (nombre_rol, permisos, descripcion) VALUES (%s, %s, %s)",
            (nombre_rol, "", ""),
        )
        return new_id

    try:
        id_rol = int(seleccion)
    except ValueError:
        print("[ERROR] Debe ingresar un número o 'nuevo'.")
        return None

    if id_rol not in [r["id_rol"] for r in filas]:
        print("[ERROR] Ese id_rol no existe.")
        return None
    return id_rol


def crear_usuario(db):
    print("\n--- Crear nuevo Usuario ---")
    username = input("Nombre de usuario (username): ").strip()
    if not username:
        print("[AVISO] El username es obligatorio.")
        return

    existente = db.fetch_one("SELECT id_usuario FROM usuario WHERE username = %s", (username,))
    if existente:
        print("[ERROR] Ya existe un usuario con ese username.")
        return

    password = input("Password: ").strip()
    if not password:
        print("[AVISO] El password es obligatorio.")
        return

    # --- Manejo de FK: id_empleado debe existir en la tabla empleado ---
    id_empleado = seleccionar_empleado(db)
    if id_empleado is None:
        print("[AVISO] Operación cancelada: se requiere un empleado válido.")
        return

    # ¿Ese empleado ya tiene usuario? (regla de negocio 1 a 1 opcional)
    ya_tiene = db.fetch_one(
        "SELECT id_usuario FROM usuario WHERE id_empleado = %s", (id_empleado,)
    )
    if ya_tiene:
        print("[AVISO] Este empleado ya tiene un usuario asignado.")
        return

    # --- Manejo de FK: id_rol ---
    id_rol = _seleccionar_o_crear_rol(db)
    if id_rol is None:
        print("[AVISO] Operación cancelada: se requiere un rol válido.")
        return

    query = """
        INSERT INTO usuario (username, password_hash, estado_activo, id_rol, id_empleado)
        VALUES (%s, %s, TRUE, %s, %s)
    """
    new_id, _ = db.execute(query, (username, _hash_password(password), id_rol, id_empleado))
    if new_id:
        print(f"[OK] Usuario creado con id_usuario = {new_id}")


def listar_usuarios(db):
    print("\n--- Lista de Usuarios ---")
    query = """
        SELECT u.id_usuario, u.username, u.estado_activo, u.ultimo_acceso,
               r.nombre_rol, e.nombre, e.apellido
        FROM usuario u
        JOIN rol r ON u.id_rol = r.id_rol
        JOIN empleado e ON u.id_empleado = e.id_empleado
        ORDER BY u.id_usuario
    """
    filas = db.fetch_all(query)
    if not filas:
        print("No hay usuarios registrados.")
        return
    for u in filas:
        estado = "ACTIVO" if u["estado_activo"] else "INACTIVO"
        print(
            f"[{u['id_usuario']}] {u['username']} - {u['nombre']} {u['apellido']} "
            f"- Rol: {u['nombre_rol']} - Estado: {estado}"
        )


def actualizar_usuario(db):
    listar_usuarios(db)
    try:
        id_usuario = int(input("\nID del usuario a actualizar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    actual = db.fetch_one("SELECT * FROM usuario WHERE id_usuario = %s", (id_usuario,))
    if not actual:
        print("[AVISO] No existe un usuario con ese ID.")
        return

    print("Deja el campo vacío para mantener el valor actual.")
    username = input(f"Username [{actual['username']}]: ").strip() or actual["username"]

    nueva_pass = input("Nuevo password (vacío = no cambiar): ").strip()
    password_hash = _hash_password(nueva_pass) if nueva_pass else actual["password_hash"]

    estado_txt = input(f"¿Activo? (s/n) [{'s' if actual['estado_activo'] else 'n'}]: ").strip().lower()
    if estado_txt in ("s", "n"):
        estado_activo = estado_txt == "s"
    else:
        estado_activo = actual["estado_activo"]

    query = """
        UPDATE usuario
        SET username = %s, password_hash = %s, estado_activo = %s
        WHERE id_usuario = %s
    """
    _, filas = db.execute(query, (username, password_hash, estado_activo, id_usuario))
    print("[OK] Usuario actualizado." if filas else "[AVISO] No se realizaron cambios.")


def eliminar_usuario(db):
    listar_usuarios(db)
    try:
        id_usuario = int(input("\nID del usuario a eliminar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    confirmacion = input("¿Confirma la eliminación? (s/n): ").strip().lower()
    if confirmacion != "s":
        print("Operación cancelada.")
        return

    _, filas = db.execute("DELETE FROM usuario WHERE id_usuario = %s", (id_usuario,))
    print("[OK] Usuario eliminado." if filas else "[AVISO] No se pudo eliminar (verifique el ID).")
