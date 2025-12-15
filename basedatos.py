import sqlite3
from datetime import datetime
from typing import List, Tuple, Optional

NOMBRE_BD = "chatbot.db"

def inicializar_basedatos():
    conexion = sqlite3.connect(NOMBRE_BD)
    cursor = conexion.cursor()
    
    with open('esquema_basedatos.sql', 'r', encoding='utf-8') as f:
        esquema = f.read()
        cursor.executescript(esquema)
    
    conexion.commit()
    conexion.close()
    print("Base de datos inicializada correctamente")

def obtener_conexion():
    conexion = sqlite3.connect(NOMBRE_BD)
    conexion.row_factory = sqlite3.Row
    return conexion

def crear_usuario(nombre_usuario: str, hash_contrasena: str) -> Optional[int]:
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nombre_usuario, hash_contrasena) VALUES (?, ?)",
            (nombre_usuario, hash_contrasena)
        )
        id_usuario = cursor.lastrowid
        conexion.commit()
        conexion.close()
        return id_usuario
    except sqlite3.IntegrityError:
        return None

def obtener_usuario_por_nombre(nombre_usuario: str) -> Optional[dict]:
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE nombre_usuario = ?", (nombre_usuario,))
    fila = cursor.fetchone()
    conexion.close()
    
    if fila:
        return {
            'id': fila['id'],
            'nombre_usuario': fila['nombre_usuario'],
            'hash_contrasena': fila['hash_contrasena'],
            'fecha_creacion': fila['fecha_creacion']
        }
    return None

def obtener_todos_usuarios() -> List[dict]:
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT id, nombre_usuario, fecha_creacion FROM usuarios")
    filas = cursor.fetchall()
    conexion.close()
    
    return [
        {
            'id': fila['id'],
            'nombre_usuario': fila['nombre_usuario'],
            'fecha_creacion': fila['fecha_creacion']
        }
        for fila in filas
    ]

def guardar_mensaje(id_usuario: int, rol: str, contenido: str):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO conversaciones (id_usuario, rol, contenido) VALUES (?, ?, ?)",
        (id_usuario, rol, contenido)
    )
    conexion.commit()
    conexion.close()

def obtener_conversaciones_usuario(id_usuario: int, limite: Optional[int] = None) -> List[dict]:
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    
    consulta = """
        SELECT rol, contenido, marca_tiempo 
        FROM conversaciones 
        WHERE id_usuario = ? 
        ORDER BY marca_tiempo ASC
    """
    
    if limite:
        consulta += f" LIMIT {limite}"
    
    cursor.execute(consulta, (id_usuario,))
    filas = cursor.fetchall()
    conexion.close()
    
    return [
        {
            'rol': fila['rol'],
            'contenido': fila['contenido'],
            'marca_tiempo': fila['marca_tiempo']
        }
        for fila in filas
    ]

def limpiar_conversaciones_usuario(id_usuario: int):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM conversaciones WHERE id_usuario = ?", (id_usuario,))
    conexion.commit()
    conexion.close()

def obtener_cantidad_conversaciones(id_usuario: int) -> int:
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT COUNT(*) as cantidad FROM conversaciones WHERE id_usuario = ?", (id_usuario,))
    fila = cursor.fetchone()
    conexion.close()
    return fila['cantidad']
