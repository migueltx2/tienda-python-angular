# operaciones para
# crear listar editar y borrar eventos tech en base de datos
from . import conexion



def obtener_eventos_tech():
    # conectar con la base de datos y obtener los eventos tech
    con = conexion.conectar()
    # usar conexion para sacar los eventos tech
    sql = "select * from eventos_tech order by id desc"
    con.row_factory = conexion.sqlite3.Row
    cur = con.cursor()
    # en python hay diccionarios -> array donde cada elementos tiene una palabra asociadada
    # numeros = [4,5,6] # numeros[0] vale 4
    # diccinario = { "uno" : 2 , "otro" : 4 }
    cur.execute(sql)
    resultado = cur.fetchall()
    cur.close()
    con.close()
    return resultado

def guardar_nuevo_evento(ponente, sala, sede, fecha, precio_entrada, estado, notas):
    con = conexion.conectar()
    cur = con.cursor()
    cur.execute(
        """
        INSERT INTO eventos_tech
            (ponente, sala, sede, fecha, precio_entrada, estado, notas)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (ponente, sala, sede, fecha, precio_entrada, estado, notas),
    )
    con.commit()
    cur.close()
    con.close()
    return cur.lastrowid # devuelve la id 

def dict_factory(cursor, row):
    return { columna[0]:row[i] for i,columna in enumerate(cursor.description)}

def obtener_eventos_json():
    con = conexion.conectar()
    sql = "select * from eventos_tech order by id desc"
    con.row_factory = dict_factory
    cur = con.cursor()
    cur.execute(sql)
    eventos = cur.fetchall()
    cur.close()
    con.close()
    return eventos

def obtener_evento_por_id(id):
    con = conexion.conectar()
    sql = "select * from eventos_tech where id = ?"
    con.row_factory = dict_factory
    cur = con.cursor()
    cur.execute( sql, [id] )
    eventos = cur.fetchone()
    cur.close()
    con.close()
    return eventos

def obtener_reservas():
    con = conexion.conectar()
    sql = """
    SELECT r.nombre, r.apellidos, r.email, e.ponente,
    strftime('%d/%m/%Y %H:%M:%S', e.fecha) AS fecha
    FROM reservas AS r
    JOIN eventos_tech AS e ON r.id_evento = e.id;
    """
    con.row_factory = conexion.sqlite3.Row
    cur = con.cursor()
    cur.execute(sql)
    resultado = cur.fetchall()
    cur.close()
    con.close()
    return resultado

def obtener_reservas_evento(evento_id):
    con = conexion.conectar()
    sql = """
    SELECT r.nombre, r.apellidos, r.email
    FROM reservas AS r
    WHERE r.id_evento = ?
    ORDER BY r.id DESC
    """
    con.row_factory = conexion.sqlite3.Row
    cur = con.cursor()
    cur.execute(sql, (evento_id,))
    resultado = cur.fetchall()
    cur.close()
    con.close()
    return resultado

def registrar_reserva_evento(data):
    con = conexion.conectar()
    cur = con.cursor()
    reserva = data.get("reserva")
    id_evento = data.get("id_evento")
    cur.execute(
        """
        INSERT INTO reservas (
            nombre, apellidos, telefono, email, dni, fecha_nacimiento,
            direccion, codigo_postal, id_evento
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            reserva.get("nombre"),
            reserva.get("apellidos"),
            reserva.get("telefono"),
            reserva.get("email"),
            reserva.get("dni"),
            reserva.get("fecha_nacimiento"),
            reserva.get("direccion"),
            reserva.get("codigo_postal"),
            id_evento,
        ),
    )
    id_reserva = cur.lastrowid
    con.commit()
    cur.close()
    con.close()
    return id_reserva

def crear_reserva_pendiente(session_id, data):
    con = conexion.conectar()
    cur = con.cursor()
    reserva = data["reserva"]
    cur.execute(
        """
        INSERT INTO reservas_pendientes (
            checkout_session_id, nombre, apellidos, telefono, email, dni,
            fecha_nacimiento, direccion, codigo_postal, id_evento
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            session_id,
            reserva["nombre"].strip(),
            reserva["apellidos"].strip(),
            reserva["telefono"].strip(),
            reserva["email"].strip(),
            reserva["dni"].strip().upper(),
            reserva["fecha_nacimiento"].strip(),
            reserva["direccion"].strip(),
            reserva["codigo_postal"].strip(),
            int(data["id_evento"]),
        ),
    )
    con.commit()
    cur.close()
    con.close()

def registrar_reserva_pagada(session_id):
    con = conexion.conectar()
    cur = con.cursor()
    try:
        cur.execute("BEGIN IMMEDIATE")
        cur.execute(
            "SELECT id FROM reservas WHERE stripe_session_id = ?",
            (session_id,),
        )
        if cur.fetchone():
            con.commit()
            return True

        cur.execute(
            """
            SELECT nombre, apellidos, telefono, email, dni, fecha_nacimiento,
                   direccion, codigo_postal, id_evento
            FROM reservas_pendientes
            WHERE checkout_session_id = ?
            """,
            (session_id,),
        )
        reserva = cur.fetchone()
        if reserva is None:
            con.rollback()
            return False

        cur.execute(
            """
            INSERT INTO reservas (
                nombre, apellidos, telefono, email, dni, fecha_nacimiento,
                direccion, codigo_postal, id_evento, stripe_session_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (*reserva, session_id),
        )
        cur.execute(
            "DELETE FROM reservas_pendientes WHERE checkout_session_id = ?",
            (session_id,),
        )
        con.commit()
        return True
    except conexion.sqlite3.Error:
        con.rollback()
        raise
    finally:
        cur.close()
        con.close()
