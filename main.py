"""
main.py
--------------------------------------------------------------------
Sistema CRUD por consola - Lavado de Carros (BDD_LAVADO_CARROS)

Menú interactivo que orquesta las operaciones Crear / Leer / Actualizar /
Eliminar de cada entidad, usando la conexión centralizada de database.py
y las funciones modularizadas de la carpeta modules/.
--------------------------------------------------------------------
"""

from database import Database

import cargo, empleado, usuario, servicio, cliente, factura
from suministro import (
    crear_categoria, listar_categorias,
    crear_suministro, listar_suministros,
    actualizar_suministro, eliminar_suministro,
)


def pausar():
    input("\nPresione ENTER para continuar...")


def submenu_cargo(db):
    while True:
        print("\n===== CARGOS =====")
        print("1. Crear cargo")
        print("2. Listar cargos")
        print("3. Actualizar cargo")
        print("4. Eliminar cargo")
        print("0. Volver")
        opcion = input("Seleccione una opción: ").strip()
        try:
            if opcion == "1":
                cargo.crear_cargo(db)
            elif opcion == "2":
                cargo.listar_cargos(db)
            elif opcion == "3":
                cargo.actualizar_cargo(db)
            elif opcion == "4":
                cargo.eliminar_cargo(db)
            elif opcion == "0":
                break
            else:
                print("[AVISO] Opción no válida.")
        except Exception as e:
            print(f"[ERROR] Ocurrió un problema inesperado: {e}")
        pausar()


def submenu_empleado(db):
    while True:
        print("\n===== EMPLEADOS =====")
        print("1. Crear empleado")
        print("2. Listar empleados")
        print("3. Actualizar empleado")
        print("4. Eliminar empleado")
        print("0. Volver")
        opcion = input("Seleccione una opción: ").strip()
        try:
            if opcion == "1":
                empleado.crear_empleado(db)
            elif opcion == "2":
                empleado.listar_empleados(db)
            elif opcion == "3":
                empleado.actualizar_empleado(db)
            elif opcion == "4":
                empleado.eliminar_empleado(db)
            elif opcion == "0":
                break
            else:
                print("[AVISO] Opción no válida.")
        except Exception as e:
            print(f"[ERROR] Ocurrió un problema inesperado: {e}")
        pausar()


def submenu_usuario(db):
    while True:
        print("\n===== USUARIOS =====")
        print("1. Crear usuario")
        print("2. Listar usuarios")
        print("3. Actualizar usuario")
        print("4. Eliminar usuario")
        print("0. Volver")
        opcion = input("Seleccione una opción: ").strip()
        try:
            if opcion == "1":
                usuario.crear_usuario(db)
            elif opcion == "2":
                usuario.listar_usuarios(db)
            elif opcion == "3":
                usuario.actualizar_usuario(db)
            elif opcion == "4":
                usuario.eliminar_usuario(db)
            elif opcion == "0":
                break
            else:
                print("[AVISO] Opción no válida.")
        except Exception as e:
            print(f"[ERROR] Ocurrió un problema inesperado: {e}")
        pausar()


def submenu_servicio(db):
    while True:
        print("\n===== SERVICIOS =====")
        print("1. Crear servicio")
        print("2. Listar servicios")
        print("3. Actualizar servicio")
        print("4. Eliminar servicio")
        print("0. Volver")
        opcion = input("Seleccione una opción: ").strip()
        try:
            if opcion == "1":
                servicio.crear_servicio(db)
            elif opcion == "2":
                servicio.listar_servicios(db)
            elif opcion == "3":
                servicio.actualizar_servicio(db)
            elif opcion == "4":
                servicio.eliminar_servicio(db)
            elif opcion == "0":
                break
            else:
                print("[AVISO] Opción no válida.")
        except Exception as e:
            print(f"[ERROR] Ocurrió un problema inesperado: {e}")
        pausar()


def submenu_suministro(db):
    while True:
        print("\n===== SUMINISTROS =====")
        print("1. Crear categoría de suministro")
        print("2. Listar categorías")
        print("3. Crear suministro")
        print("4. Listar suministros")
        print("5. Actualizar suministro")
        print("6. Eliminar suministro")
        print("0. Volver")
        opcion = input("Seleccione una opción: ").strip()
        try:
            if opcion == "1":
                crear_categoria(db)
            elif opcion == "2":
                listar_categorias(db)
            elif opcion == "3":
                crear_suministro(db)
            elif opcion == "4":
                listar_suministros(db)
            elif opcion == "5":
                actualizar_suministro(db)
            elif opcion == "6":
                eliminar_suministro(db)
            elif opcion == "0":
                break
            else:
                print("[AVISO] Opción no válida.")
        except Exception as e:
            print(f"[ERROR] Ocurrió un problema inesperado: {e}")
        pausar()


def submenu_cliente(db):
    while True:
        print("\n===== CLIENTES =====")
        print("1. Crear cliente")
        print("2. Listar clientes")
        print("3. Actualizar cliente")
        print("4. Eliminar cliente")
        print("0. Volver")
        opcion = input("Seleccione una opción: ").strip()
        try:
            if opcion == "1":
                cliente.crear_cliente(db)
            elif opcion == "2":
                cliente.listar_clientes(db)
            elif opcion == "3":
                cliente.actualizar_cliente(db)
            elif opcion == "4":
                cliente.eliminar_cliente(db)
            elif opcion == "0":
                break
            else:
                print("[AVISO] Opción no válida.")
        except Exception as e:
            print(f"[ERROR] Ocurrió un problema inesperado: {e}")
        pausar()


def submenu_factura(db):
    while True:
        print("\n===== FACTURAS =====")
        print("1. Crear factura (con detalle de servicios)")
        print("2. Listar facturas")
        print("3. Ver detalle de una factura")
        print("4. Actualizar factura / gestionar detalle")
        print("5. Eliminar factura")
        print("0. Volver")
        opcion = input("Seleccione una opción: ").strip()
        try:
            if opcion == "1":
                factura.crear_factura(db)
            elif opcion == "2":
                factura.listar_facturas(db)
            elif opcion == "3":
                factura.ver_detalle_factura(db)
            elif opcion == "4":
                factura.actualizar_factura(db)
            elif opcion == "5":
                factura.eliminar_factura(db)
            elif opcion == "0":
                break
            else:
                print("[AVISO] Opción no válida.")
        except Exception as e:
            print(f"[ERROR] Ocurrió un problema inesperado: {e}")
        pausar()


def menu_principal():
    db = Database()
    try:
        while True:
            print("\n" + "=" * 50)
            print(" SISTEMA DE GESTIÓN - LAVADO DE CARROS")
            print("=" * 50)
            print("1. Gestión de Cargos")
            print("2. Gestión de Empleados")
            print("3. Gestión de Usuarios")
            print("4. Gestión de Servicios")
            print("5. Gestión de Suministros")
            print("6. Gestión de Clientes")
            print("7. Gestión de Facturas")
            print("0. Salir")
            print("=" * 50)

            opcion = input("Seleccione una opción: ").strip()
            try:
                if opcion == "1":
                    submenu_cargo(db)
                elif opcion == "2":
                    submenu_empleado(db)
                elif opcion == "3":
                    submenu_usuario(db)
                elif opcion == "4":
                    submenu_servicio(db)
                elif opcion == "5":
                    submenu_suministro(db)
                elif opcion == "6":
                    submenu_cliente(db)
                elif opcion == "7":
                    submenu_factura(db)
                elif opcion == "0":
                    print("Saliendo del sistema. ¡Hasta pronto!")
                    break
                else:
                    print("[AVISO] Opción no válida, intente de nuevo.")
            except KeyboardInterrupt:
                print("\n[AVISO] Operación interrumpida por el usuario.")
            except Exception as e:
                print(f"[ERROR] Ocurrió un error inesperado en el menú: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    menu_principal()
