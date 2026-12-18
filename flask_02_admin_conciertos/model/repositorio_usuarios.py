from . import conexion


def obtener_usuarios():
    con = conexion.conectar()
    con.row_factory = conexion.sqlite3.Row
    cur = con.cursor()
    cur.execute("SELECT * FROM usuarios ORDER BY id DESC")
    resultado = cur.fetchall()
    cur.close()
    con.close()
    return resultado


def obtener_usuario_por_id(usuario_id):
    con = conexion.conectar()
    con.row_factory = conexion.sqlite3.Row
    cur = con.cursor()
    cur.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))
    resultado = cur.fetchone()
    cur.close()
    con.close()
    return resultado


def existe_email(email, usuario_id=None):
    con = conexion.conectar()
    cur = con.cursor()
    if usuario_id is None:
        cur.execute("SELECT COUNT(*) FROM usuarios WHERE email = ?", (email,))
    else:
        cur.execute(
            "SELECT COUNT(*) FROM usuarios WHERE email = ? AND id != ?",
            (email, usuario_id),
        )
    existe = cur.fetchone()[0] > 0
    cur.close()
    con.close()
    return existe


def guardar_usuario(nombre, email, rol, estado):
    con = conexion.conectar()
    cur = con.cursor()
    cur.execute(
        """
        INSERT INTO usuarios (nombre, email, rol, estado)
        VALUES (?, ?, ?, ?)
        """,
        (nombre, email, rol, estado),
    )
    con.commit()
    cur.close()
    con.close()


def actualizar_usuario(usuario_id, nombre, email, rol, estado):
    con = conexion.conectar()
    cur = con.cursor()
    cur.execute(
        """
        UPDATE usuarios
        SET nombre = ?, email = ?, rol = ?, estado = ?
        WHERE id = ?
        """,
        (nombre, email, rol, estado, usuario_id),
    )
    con.commit()
    cur.close()
    con.close()


def eliminar_usuario(usuario_id):
    con = conexion.conectar()
    cur = con.cursor()
    cur.execute("DELETE FROM usuarios WHERE id = ?", (usuario_id,))
    con.commit()
    cur.close()
    con.close()
