# traer los modulos de sqlite - es como el h2 de java
import sqlite3
import os

DB_PATH = os.path.join( os.path.dirname(__file__) , "eventos_tech.db" )

def conectar():
    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA foreign_keys = ON")
    iniciar_bd(con)
    return con 

def iniciar_bd(con):
    # crear las tablas de la aplicacion si no existen
    cursor = con.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS eventos_tech (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ponente TEXT NOT NULL,
        sala TEXT NOT NULL,
        sede TEXT NOT NULL,
        fecha TEXT NOT NULL,          -- Formato recomendado: 'YYYY-MM-DD HH:MM'
        precio_entrada REAL,
        estado TEXT DEFAULT 'Programado', -- Ej: 'Programado', 'Completo', 'Cancelado'
        notas TEXT
    );
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS reservas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        apellidos TEXT NOT NULL,
        telefono TEXT NOT NULL,
        email TEXT NOT NULL,
        dni TEXT NOT NULL DEFAULT '',
        fecha_nacimiento TEXT NOT NULL DEFAULT '',
        direccion TEXT NOT NULL DEFAULT '',
        codigo_postal TEXT NOT NULL DEFAULT '',
        id_evento INTEGER NOT NULL,
        FOREIGN KEY (id_evento) REFERENCES eventos_tech(id)
    );
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS reservas_pendientes (
        checkout_session_id TEXT PRIMARY KEY,
        nombre TEXT NOT NULL,
        apellidos TEXT NOT NULL,
        telefono TEXT NOT NULL,
        email TEXT NOT NULL,
        dni TEXT NOT NULL,
        fecha_nacimiento TEXT NOT NULL,
        direccion TEXT NOT NULL,
        codigo_postal TEXT NOT NULL,
        id_evento INTEGER NOT NULL,
        FOREIGN KEY (id_evento) REFERENCES eventos_tech(id)
    );
    ''')

    cursor.execute("PRAGMA table_info(reservas)")
    columnas_reservas = {fila[1] for fila in cursor.fetchall()}
    for columna in ("dni", "fecha_nacimiento", "direccion", "codigo_postal"):
        if columna not in columnas_reservas:
            cursor.execute(
                f"ALTER TABLE reservas ADD COLUMN {columna} TEXT NOT NULL DEFAULT ''"
            )
    if "stripe_session_id" not in columnas_reservas:
        cursor.execute("ALTER TABLE reservas ADD COLUMN stripe_session_id TEXT")
    cursor.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_reservas_stripe_session_id "
        "ON reservas(stripe_session_id)"
    )

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        rol TEXT NOT NULL DEFAULT 'Usuario',
        estado TEXT NOT NULL DEFAULT 'Activo'
    );
    ''')

    cursor.execute("SELECT COUNT(*) FROM usuarios")
    cantidad_usuarios = cursor.fetchone()[0]

    if cantidad_usuarios == 0:
        usuarios_prueba = [
            ("Ana García", "ana.garcia@example.com", "Administrador", "Activo"),
            ("Carlos López", "carlos.lopez@example.com", "Editor", "Activo"),
            ("María Torres", "maria.torres@example.com", "Usuario", "Inactivo"),
        ]
        cursor.executemany('''
            INSERT INTO usuarios (nombre, email, rol, estado)
            VALUES (?, ?, ?, ?)
        ''', usuarios_prueba)
        con.commit()

    # Verificar si la tabla está vacía
    cursor.execute("SELECT COUNT(*) FROM eventos_tech")
    cantidad_registros = cursor.fetchone()[0]

    if cantidad_registros == 0:
        eventos_prueba = [
            ("Elena Rostova", "Auditorio Principal", "Madrid", "2026-10-15 10:00", 25.00, "Programado", "Charla inaugural sobre IA generativa"),
            ("Carlos Mendoza", "Sala Turing", "Barcelona", "2026-10-15 12:30", 15.50, "Completo", "Taller práctico de ciberseguridad ofensiva"),
            ("Sofía Chen", "Sala Lovelace", "Madrid", "2026-10-16 09:30", 0.00, "Programado", "Evento gratuito patrocinado por la comunidad"),
            ("Javier Morales", "Auditorio B", "Valencia", "2026-10-16 16:00", 30.00, "Programado", "Arquitectura de microservicios en la nube"),
            ("Ana Belén Ruiz", "Sala Hopper", "Sevilla", "2026-10-17 11:00", 20.00, "Cancelado", "Pospuesto por problemas logísticos del ponente"),
            ("Marcus Vance", "Auditorio Principal", "Madrid", "2026-10-18 17:30", 45.00, "Completo", "Mesa redonda sobre computación cuántica"),
            ("Lucía Fernández", "Sala Torvalds", "Bilbao", "2026-10-19 10:00", 10.00, "Programado", "Introducción al desarrollo del kernel Linux"),
            ("David Kim", "Sala Neumann", "Barcelona", "2026-10-20 15:00", 35.00, "Programado", "Optimización de bases de datos SQLite y PostgreSQL"),
            ("Marta Jiménez", "Sala Berners-Lee", "Málaga", "2026-10-21 18:00", 0.00, "Programado", "Networking y desarrollo web moderno"),
            ("Roberto Gómez", "Auditorio Norte", "Zaragoza", "2026-10-22 11:30", 18.00, "Completo", "Despliegue continuo con contenedores")
        ]

        cursor.executemany('''
            INSERT INTO eventos_tech (ponente, sala, sede, fecha, precio_entrada, estado, notas)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', eventos_prueba)

        # Recuerda confirmar los cambios en la conexión
        con.commit()
