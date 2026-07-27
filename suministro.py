"""
modules/suministro.py
CRUD para CATEGORIA_SUMINISTRO y SUMINISTRO.
SUMINISTRO depende de CATEGORIA_SUMINISTRO (FK id_categoria).
"""


# =====================================================================
# CATEGORIA_SUMINISTRO
# =====================================================================
def crear_categoria(db):
    print("\n--- Crear nueva Categoría de Suministro ---")
    nombre = input("Nombre de la categoría: ").strip()
    if not nombre:
        print("[AVISO] El nombre es obligatorio.")
        return
    descripcion = input("Descripción (opcional): ").strip()

    new_id, _ = db.execute(
        "INSERT INTO categoria_suministro (nombre_categoria, descripcion) VALUES (%s, %s)",
        (nombre, descripcion),
    )
    if new_id:
        print(f"[OK] Categoría creada con id_categoria = {new_id}")


def listar_categorias(db):
    print("\n--- Categorías de Suministro ---")
    filas = db.fetch_all("SELECT * FROM categoria_suministro ORDER BY id_categoria")
    if not filas:
        print("No hay categorías registradas.")
        return
    for c in filas:
        print(f"[{c['id_categoria']}] {c['nombre_categoria']} - {c['descripcion'] or 's/d'}")


def seleccionar_categoria(db):
    """Helper de FK usado por crear_suministro / actualizar_suministro."""
    filas = db.fetch_all(
        "SELECT id_categoria, nombre_categoria FROM categoria_suministro ORDER BY id_categoria"
    )
    if not filas:
        print("[AVISO] No hay categorías registradas. Debe crear una primero.")
        return None

    print("\nCategorías disponibles:")
    for c in filas:
        print(f"  [{c['id_categoria']}] {c['nombre_categoria']}")

    try:
        id_categoria = int(input("Seleccione id_categoria: ").strip())
    except ValueError:
        print("[ERROR] Debe ingresar un número.")
        return None

    if id_categoria not in [c["id_categoria"] for c in filas]:
        print("[ERROR] Esa id_categoria no existe.")
        return None
    return id_categoria


# =====================================================================
# SUMINISTRO
# =====================================================================
def crear_suministro(db):
    print("\n--- Crear nuevo Suministro ---")
    nombre = input("Nombre: ").strip()
    if not nombre:
        print("[AVISO] El nombre es obligatorio.")
        return
    descripcion = input("Descripción (opcional): ").strip()
    unidad = input("Unidad de medida (ej. litros, unidades): ").strip()

    try:
        stock_actual = float(input("Stock actual: ").strip())
        stock_minimo = float(input("Stock mínimo: ").strip())
        precio_unitario = float(input("Precio unitario: ").strip())
    except ValueError:
        print("[ERROR] Stock y precio deben ser numéricos.")
        return

    # --- Manejo de FK: id_categoria debe existir ---
    id_categoria = seleccionar_categoria(db)
    if id_categoria is None:
        print("[AVISO] Operación cancelada: se requiere una categoría válida.")
        return

    query = """
        INSERT INTO suministro
            (nombre, descripcion, unidad_medida, stock_actual, stock_minimo,
             precio_unitario, id_categoria)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    params = (nombre, descripcion, unidad, stock_actual, stock_minimo, precio_unitario, id_categoria)
    new_id, _ = db.execute(query, params)
    if new_id:
        print(f"[OK] Suministro creado con id_suministro = {new_id}")


def listar_suministros(db):
    print("\n--- Lista de Suministros ---")
    query = """
        SELECT s.id_suministro, s.nombre, s.stock_actual, s.stock_minimo,
               s.precio_unitario, c.nombre_categoria
        FROM suministro s
        JOIN categoria_suministro c ON s.id_categoria = c.id_categoria
        ORDER BY s.id_suministro
    """
    filas = db.fetch_all(query)
    if not filas:
        print("No hay suministros registrados.")
        return
    for s in filas:
        alerta = " ⚠ STOCK BAJO" if s["stock_actual"] <= s["stock_minimo"] else ""
        print(
            f"[{s['id_suministro']}] {s['nombre']} - Categoría: {s['nombre_categoria']} "
            f"- Stock: {s['stock_actual']} (mín. {s['stock_minimo']}) "
            f"- Precio: {s['precio_unitario']}{alerta}"
        )


def actualizar_suministro(db):
    listar_suministros(db)
    try:
        id_suministro = int(input("\nID del suministro a actualizar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    actual = db.fetch_one("SELECT * FROM suministro WHERE id_suministro = %s", (id_suministro,))
    if not actual:
        print("[AVISO] No existe un suministro con ese ID.")
        return

    print("Deja el campo vacío para mantener el valor actual.")
    nombre = input(f"Nombre [{actual['nombre']}]: ").strip() or actual["nombre"]

    stock_txt = input(f"Stock actual [{actual['stock_actual']}]: ").strip()
    try:
        stock_actual = float(stock_txt) if stock_txt else actual["stock_actual"]
    except ValueError:
        print("[ERROR] El stock debe ser numérico. Operación cancelada.")
        return

    precio_txt = input(f"Precio unitario [{actual['precio_unitario']}]: ").strip()
    try:
        precio_unitario = float(precio_txt) if precio_txt else actual["precio_unitario"]
    except ValueError:
        print("[ERROR] El precio debe ser numérico. Operación cancelada.")
        return

    cambiar_cat = input("¿Cambiar categoría? (s/n): ").strip().lower()
    id_categoria = actual["id_categoria"]
    if cambiar_cat == "s":
        nueva_cat = seleccionar_categoria(db)
        if nueva_cat is not None:
            id_categoria = nueva_cat

    query = """
        UPDATE suministro
        SET nombre = %s, stock_actual = %s, precio_unitario = %s, id_categoria = %s
        WHERE id_suministro = %s
    """
    params = (nombre, stock_actual, precio_unitario, id_categoria, id_suministro)
    _, filas = db.execute(query, params)
    print("[OK] Suministro actualizado." if filas else "[AVISO] No se realizaron cambios.")


def eliminar_suministro(db):
    listar_suministros(db)
    try:
        id_suministro = int(input("\nID del suministro a eliminar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    confirmacion = input("¿Confirma la eliminación? (s/n): ").strip().lower()
    if confirmacion != "s":
        print("Operación cancelada.")
        return

    _, filas = db.execute("DELETE FROM suministro WHERE id_suministro = %s", (id_suministro,))
    if filas:
        print("[OK] Suministro eliminado.")
    else:
        print("[AVISO] No se pudo eliminar. Verifique que no tenga movimientos asociados.")
