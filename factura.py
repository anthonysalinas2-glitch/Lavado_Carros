"""
modules/factura.py
CRUD para FACTURA y DETALLE_FACTURA.

FACTURA depende de CLIENTE (id_cliente) y EMPLEADO (id_empleado).
DETALLE_FACTURA depende de FACTURA (id_factura) y SERVICIO (id_servicio).

Este módulo también recalcula subtotal/impuesto/total de la factura
cada vez que se agrega o elimina un detalle, para mantener consistencia.
"""

from datetime import datetime

from cliente import seleccionar_cliente
from empleado import seleccionar_empleado
from servicio import seleccionar_servicio

IMPUESTO_TASA = 0.15  # 15% - ajustar según la legislación local


# =====================================================================
# Helpers internos
# =====================================================================
def _recalcular_totales(db, id_factura):
    """Recalcula subtotal, impuesto y total de una factura a partir de
    sus detalles, y actualiza el registro en la base de datos."""
    fila = db.fetch_one(
        "SELECT COALESCE(SUM(subtotal), 0) AS suma FROM detalle_factura WHERE id_factura = %s",
        (id_factura,),
    )
    subtotal = float(fila["suma"]) if fila else 0.0
    impuesto = round(subtotal * IMPUESTO_TASA, 2)
    total = round(subtotal + impuesto, 2)

    db.execute(
        "UPDATE factura SET subtotal = %s, impuesto = %s, total = %s WHERE id_factura = %s",
        (subtotal, impuesto, total, id_factura),
    )


def _generar_numero_factura(db):
    fila = db.fetch_one("SELECT COUNT(*) AS total FROM factura")
    consecutivo = (fila["total"] if fila else 0) + 1
    return f"FAC-{datetime.now().strftime('%Y%m')}-{consecutivo:05d}"


# =====================================================================
# FACTURA
# =====================================================================
def crear_factura(db):
    print("\n--- Crear nueva Factura ---")

    # --- Manejo de FK: id_cliente ---
    id_cliente = seleccionar_cliente(db)
    if id_cliente is None:
        print("[AVISO] Operación cancelada: se requiere un cliente válido.")
        return

    # --- Manejo de FK: id_empleado ---
    id_empleado = seleccionar_empleado(db)
    if id_empleado is None:
        print("[AVISO] Operación cancelada: se requiere un empleado válido.")
        return

    metodo_pago = input("Método de pago (Efectivo/Tarjeta/Transferencia): ").strip() or "Efectivo"
    numero_factura = _generar_numero_factura(db)

    query = """
        INSERT INTO factura
            (numero_factura, subtotal, impuesto, total, metodo_pago, estado, id_cliente, id_empleado)
        VALUES (%s, 0, 0, 0, %s, 'PENDIENTE', %s, %s)
    """
    new_id, _ = db.execute(query, (numero_factura, metodo_pago, id_cliente, id_empleado))
    if not new_id:
        return
    print(f"[OK] Factura creada con id_factura = {new_id} (Número: {numero_factura})")

    agregar = input("¿Desea agregar servicios a esta factura ahora? (s/n): ").strip().lower()
    while agregar == "s":
        _agregar_detalle(db, new_id)
        agregar = input("¿Agregar otro servicio? (s/n): ").strip().lower()


def _agregar_detalle(db, id_factura):
    """Agrega una línea de DETALLE_FACTURA validando la FK a servicio."""
    servicio = seleccionar_servicio(db)
    if servicio is None:
        print("[AVISO] No se agregó el servicio.")
        return

    try:
        cantidad = int(input("Cantidad: ").strip())
        if cantidad <= 0:
            raise ValueError
    except ValueError:
        print("[ERROR] La cantidad debe ser un entero positivo.")
        return

    precio_unitario = float(servicio["precio"])
    subtotal_linea = round(precio_unitario * cantidad, 2)

    query = """
        INSERT INTO detalle_factura (id_factura, id_servicio, cantidad, precio_unitario, subtotal)
        VALUES (%s, %s, %s, %s, %s)
    """
    db.execute(query, (id_factura, servicio["id_servicio"], cantidad, precio_unitario, subtotal_linea))
    _recalcular_totales(db, id_factura)
    print(f"[OK] Servicio agregado. Subtotal de línea: {subtotal_linea}")


def listar_facturas(db):
    print("\n--- Lista de Facturas ---")
    query = """
        SELECT f.id_factura, f.numero_factura, f.fecha, f.total, f.estado,
               c.nombre AS nombre_cliente, e.nombre AS nombre_empleado
        FROM factura f
        JOIN cliente c ON f.id_cliente = c.id_cliente
        JOIN empleado e ON f.id_empleado = e.id_empleado
        ORDER BY f.id_factura
    """
    filas = db.fetch_all(query)
    if not filas:
        print("No hay facturas registradas.")
        return
    for f in filas:
        print(
            f"[{f['id_factura']}] {f['numero_factura']} - {f['fecha']} "
            f"- Cliente: {f['nombre_cliente']} - Atendió: {f['nombre_empleado']} "
            f"- Total: {f['total']} - Estado: {f['estado']}"
        )


def ver_detalle_factura(db):
    try:
        id_factura = int(input("\nID de la factura a consultar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    factura = db.fetch_one("SELECT * FROM factura WHERE id_factura = %s", (id_factura,))
    if not factura:
        print("[AVISO] No existe una factura con ese ID.")
        return

    detalles = db.fetch_all(
        """
        SELECT d.id_detalle, s.nombre_servicio, d.cantidad, d.precio_unitario, d.subtotal
        FROM detalle_factura d
        JOIN servicio s ON d.id_servicio = s.id_servicio
        WHERE d.id_factura = %s
        """,
        (id_factura,),
    )

    print(f"\nFactura {factura['numero_factura']} - Estado: {factura['estado']}")
    print("-" * 60)
    if not detalles:
        print("Sin servicios agregados todavía.")
    for d in detalles:
        print(
            f"  [{d['id_detalle']}] {d['nombre_servicio']} x{d['cantidad']} "
            f"@ {d['precio_unitario']} = {d['subtotal']}"
        )
    print("-" * 60)
    print(f"Subtotal: {factura['subtotal']}  Impuesto: {factura['impuesto']}  Total: {factura['total']}")


def actualizar_factura(db):
    """Actualiza campos generales de la factura (estado, método de pago)
    y permite agregar o eliminar líneas de detalle."""
    listar_facturas(db)
    try:
        id_factura = int(input("\nID de la factura a actualizar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    actual = db.fetch_one("SELECT * FROM factura WHERE id_factura = %s", (id_factura,))
    if not actual:
        print("[AVISO] No existe una factura con ese ID.")
        return

    print("Deja el campo vacío para mantener el valor actual.")
    metodo_pago = input(f"Método de pago [{actual['metodo_pago']}]: ").strip() or actual["metodo_pago"]
    estado = input(f"Estado (PENDIENTE/PAGADA/ANULADA) [{actual['estado']}]: ").strip() or actual["estado"]

    db.execute(
        "UPDATE factura SET metodo_pago = %s, estado = %s WHERE id_factura = %s",
        (metodo_pago, estado, id_factura),
    )
    print("[OK] Datos generales de la factura actualizados.")

    opcion = input("¿Agregar (a), eliminar (e) un detalle, o continuar (enter)? ").strip().lower()
    if opcion == "a":
        _agregar_detalle(db, id_factura)
    elif opcion == "e":
        ver_detalle_factura(db)
        try:
            id_detalle = int(input("ID del detalle a eliminar: ").strip())
        except ValueError:
            print("[ERROR] El ID debe ser numérico.")
            return
        _, filas = db.execute(
            "DELETE FROM detalle_factura WHERE id_detalle = %s AND id_factura = %s",
            (id_detalle, id_factura),
        )
        if filas:
            _recalcular_totales(db, id_factura)
            print("[OK] Detalle eliminado y totales recalculados.")
        else:
            print("[AVISO] No se encontró ese detalle en esta factura.")


def eliminar_factura(db):
    listar_facturas(db)
    try:
        id_factura = int(input("\nID de la factura a eliminar: ").strip())
    except ValueError:
        print("[ERROR] El ID debe ser numérico.")
        return

    confirmacion = input(
        "Esto eliminará también todos sus detalles. ¿Confirma? (s/n): "
    ).strip().lower()
    if confirmacion != "s":
        print("Operación cancelada.")
        return

    # Los detalles se eliminan en cascada por la FK (ON DELETE CASCADE)
    _, filas = db.execute("DELETE FROM factura WHERE id_factura = %s", (id_factura,))
    print("[OK] Factura eliminada." if filas else "[AVISO] No se pudo eliminar (verifique el ID).")
