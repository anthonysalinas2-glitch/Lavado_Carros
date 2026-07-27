"""
database.py
--------------------------------------------------------------------
Módulo centralizado de conexión a la base de datos MySQL para el
Sistema de Lavado de Carros (BDD_LAVADO_CARROS).

Todos los módulos de CRUD importan la clase Database desde aquí,
en vez de abrir conexiones propias. Esto evita conexiones huérfanas
y centraliza el manejo de errores de la capa SQL.

Requiere:
    pip install mysql-connector-python

Configura las credenciales mediante variables de entorno
(recomendado) o edita directamente los valores por defecto abajo.
--------------------------------------------------------------------
"""

import os
import sys

import mysql.connector
from mysql.connector import Error


class Database:
    """Encapsula la conexión y las operaciones básicas contra MySQL."""

    def __init__(self):
        self.config = {
            "host": os.getenv("DB_HOST", "localhost"),
            "user": os.getenv("DB_USER", "root"),
            "password": os.getenv("DB_PASSWORD", "Anthony_20_2003"),
            "database": os.getenv("DB_NAME", "lavado_carros"),
            "port": int(os.getenv("DB_PORT", "3306")),
        }
        self.connection = None

    # ------------------------------------------------------------------
    # Conexión
    # ------------------------------------------------------------------
    def connect(self):
        """Abre la conexión si no existe una activa y la retorna."""
        if self.connection is not None and self.connection.is_connected():
            return self.connection
        try:
            self.connection = mysql.connector.connect(**self.config)
            return self.connection
        except Error as e:
            print(f"[ERROR] No fue posible conectar a la base de datos: {e}")
            sys.exit(1)

    def close(self):
        """Cierra la conexión activa, si existe."""
        if self.connection is not None and self.connection.is_connected():
            self.connection.close()

    # ------------------------------------------------------------------
    # Helpers genéricos usados por todos los módulos de CRUD
    # ------------------------------------------------------------------
    def fetch_all(self, query, params=None):
        """Ejecuta un SELECT y devuelve todas las filas como diccionarios."""
        conn = self.connect()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, params or ())
            return cursor.fetchall()
        except Error as e:
            print(f"[ERROR] Falló la consulta: {e}")
            return []
        finally:
            cursor.close()

    def fetch_one(self, query, params=None):
        """Ejecuta un SELECT y devuelve una sola fila como diccionario."""
        conn = self.connect()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, params or ())
            return cursor.fetchone()
        except Error as e:
            print(f"[ERROR] Falló la consulta: {e}")
            return None
        finally:
            cursor.close()

    def execute(self, query, params=None):
        """
        Ejecuta INSERT/UPDATE/DELETE.
        Devuelve una tupla (lastrowid, rowcount).
        En caso de error hace rollback y devuelve (None, 0).
        """
        conn = self.connect()
        cursor = conn.cursor()
        try:
            cursor.execute(query, params or ())
            conn.commit()
            return cursor.lastrowid, cursor.rowcount
        except Error as e:
            conn.rollback()
            print(f"[ERROR] Falló la operación en la base de datos: {e}")
            return None, 0
        finally:
            cursor.close()
