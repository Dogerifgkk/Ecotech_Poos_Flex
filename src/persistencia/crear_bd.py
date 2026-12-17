# persistencia/crear_bd.py
from datetime import date
from persistencia.conexion import obtener_motor, transaccion

SQL_SQLITE = {
    "departamento": '''
        CREATE TABLE IF NOT EXISTS departamento (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT
        )''',
    "empleado": '''
        CREATE TABLE IF NOT EXISTS empleado (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            correo TEXT NOT NULL,
                        direccion TEXT NOT NULL DEFAULT '',
            telefono TEXT NOT NULL DEFAULT '',
            fecha_inicio_contrato TEXT,
            salario REAL NOT NULL DEFAULT 0,
            departamento_id INTEGER REFERENCES departamento(id)
        )''',
    "usuario": '''
        CREATE TABLE IF NOT EXISTS usuario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            empleado_id INTEGER NOT NULL UNIQUE REFERENCES empleado(id),
            nombre_usuario TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            rol TEXT NOT NULL DEFAULT 'empleado'
        )''',
    "indicador": '''
        CREATE TABLE IF NOT EXISTS indicador (
            codigo VARCHAR(10) NOT NULL,
            fecha CHAR(10) NOT NULL,
            valor REAL NOT NULL,
            PRIMARY KEY (codigo, fecha)
        )''',
}

SQL_MYSQL = {
    "departamento": '''
        CREATE TABLE IF NOT EXISTS departamento (
            id INT PRIMARY KEY AUTO_INCREMENT,
            nombre VARCHAR(100) NOT NULL,
            descripcion VARCHAR(255)
        )''',
    "empleado": '''
        CREATE TABLE IF NOT EXISTS empleado (
            id INT PRIMARY KEY AUTO_INCREMENT,
            nombre VARCHAR(100) NOT NULL,
            correo VARCHAR(150) NOT NULL,
                        direccion VARCHAR(150) NOT NULL DEFAULT '',
            telefono VARCHAR(25) NOT NULL DEFAULT '',
            fecha_inicio_contrato DATE NULL,
            salario DOUBLE NOT NULL DEFAULT 0,
            departamento_id INT NULL,
            FOREIGN KEY (departamento_id) REFERENCES departamento(id)
        )''',
    "usuario": '''
        CREATE TABLE IF NOT EXISTS usuario (
            id INT PRIMARY KEY AUTO_INCREMENT,
            empleado_id INT NOT NULL UNIQUE,
            nombre_usuario VARCHAR(40) NOT NULL UNIQUE,
            password_hash VARCHAR(100) NOT NULL,
            rol VARCHAR(10) NOT NULL DEFAULT 'empleado',
            FOREIGN KEY (empleado_id) REFERENCES empleado(id)
        )''',
    "indicador": '''
        CREATE TABLE IF NOT EXISTS indicador (
            codigo VARCHAR(10) NOT NULL,
            fecha CHAR(10) NOT NULL,
            valor DOUBLE NOT NULL,
            PRIMARY KEY (codigo, fecha)
        )''',
}

SQL_SQLITE["proyecto"] = '''
    CREATE TABLE IF NOT EXISTS proyecto (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        descripcion TEXT NOT NULL DEFAULT '',
        fecha_inicio TEXT NOT NULL
    )'''
SQL_SQLITE["empleado_proyecto"] = '''
    CREATE TABLE IF NOT EXISTS empleado_proyecto (
        empleado_id INTEGER NOT NULL REFERENCES empleado(id),
        proyecto_id INTEGER NOT NULL REFERENCES proyecto(id),
        PRIMARY KEY (empleado_id, proyecto_id)
    )'''
SQL_MYSQL["proyecto"] = '''
    CREATE TABLE IF NOT EXISTS proyecto (
        id INT PRIMARY KEY AUTO_INCREMENT,
        nombre VARCHAR(100) NOT NULL,
        descripcion VARCHAR(255) NOT NULL DEFAULT '',
        fecha_inicio DATE NOT NULL
    )'''
SQL_MYSQL["empleado_proyecto"] = '''
    CREATE TABLE IF NOT EXISTS empleado_proyecto (
        empleado_id INT NOT NULL,
        proyecto_id INT NOT NULL,
        PRIMARY KEY (empleado_id, proyecto_id),
        FOREIGN KEY (empleado_id) REFERENCES empleado(id),
        FOREIGN KEY (proyecto_id) REFERENCES proyecto(id)
    )'''

SQL_SQLITE["registro_tiempo"] = '''
    CREATE TABLE IF NOT EXISTS registro_tiempo (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        empleado_id INTEGER NOT NULL REFERENCES empleado(id),
        proyecto_id INTEGER NOT NULL REFERENCES proyecto(id),
        fecha TEXT NOT NULL,
        horas REAL NOT NULL,
        descripcion TEXT NOT NULL DEFAULT ''
    )'''
SQL_MYSQL["registro_tiempo"] = '''
    CREATE TABLE IF NOT EXISTS registro_tiempo (
        id INT PRIMARY KEY AUTO_INCREMENT,
        empleado_id INT NOT NULL,
        proyecto_id INT NOT NULL,
        fecha DATE NOT NULL,
        horas DOUBLE NOT NULL,
        descripcion VARCHAR(255) NOT NULL DEFAULT '',
        FOREIGN KEY (empleado_id) REFERENCES empleado(id),
        FOREIGN KEY (proyecto_id) REFERENCES proyecto(id)
    )'''

ORDEN = ["departamento", "empleado", "usuario", "indicador",
         "proyecto", "empleado_proyecto", "registro_tiempo"]   # respeta las FK


def _columnas(cursor, tabla):
    """Nombres de las columnas que ya tiene una tabla."""
    if obtener_motor() == "sqlite":
        cursor.execute(f"PRAGMA table_info({tabla})")
        return {fila[1] for fila in cursor.fetchall()}
    cursor.execute(f"SHOW COLUMNS FROM {tabla}")
    return {fila[0] for fila in cursor.fetchall()}


def _agregar_columnas_faltantes(cursor, tabla, definiciones):
    """Migración: agrega solo las columnas que la tabla antigua todavía no tiene."""
    existentes = _columnas(cursor, tabla)
    for nombre, definicion in definiciones.items():
        if nombre not in existentes:
            cursor.execute(f"ALTER TABLE {tabla} ADD COLUMN {nombre} {definicion}")


def migrar(cursor):
    es_sqlite = obtener_motor() == "sqlite"
    # usuario: columna rol
    _agregar_columnas_faltantes(cursor, "usuario", {
        "rol": ("TEXT NOT NULL DEFAULT 'empleado'" if es_sqlite
                else "VARCHAR(10) NOT NULL DEFAULT 'empleado'"),
    })
    _agregar_columnas_faltantes(cursor, "proyecto", {
        "estado": ("TEXT NOT NULL DEFAULT 'activo'" if es_sqlite
                   else "VARCHAR(10) NOT NULL DEFAULT 'activo'"),
    })
    _agregar_columnas_faltantes(cursor, "registro_tiempo", {
        "estado": ("TEXT NOT NULL DEFAULT 'pendiente'" if es_sqlite
                   else "VARCHAR(10) NOT NULL DEFAULT 'pendiente'"),
        "motivo_rechazo": ("TEXT NOT NULL DEFAULT ''" if es_sqlite
                           else "VARCHAR(255) NOT NULL DEFAULT ''"),
        "revisado_por": "INTEGER" if es_sqlite else "INT NULL",
        "fecha_revision": "TEXT" if es_sqlite else "DATE NULL",
    })
    # empleado: atributos del UML que antes no se guardaban
    _agregar_columnas_faltantes(cursor, "empleado", {
        "direccion": ("TEXT NOT NULL DEFAULT ''" if es_sqlite
                      else "VARCHAR(150) NOT NULL DEFAULT ''"),
        "telefono": ("TEXT NOT NULL DEFAULT ''" if es_sqlite
                     else "VARCHAR(25) NOT NULL DEFAULT ''"),
        "fecha_inicio_contrato": "TEXT" if es_sqlite else "DATE NULL",
        "salario": ("REAL NOT NULL DEFAULT 0" if es_sqlite
                    else "DOUBLE NOT NULL DEFAULT 0"),
    })
    # empleados antiguos sin fecha: se les asigna la fecha de hoy
    marca = "?" if es_sqlite else "%s"
    cursor.execute(
        f"UPDATE empleado SET fecha_inicio_contrato = {marca} "
        "WHERE fecha_inicio_contrato IS NULL",
        (date.today().isoformat(),),
    )

def crear_tablas():
    sql = SQL_SQLITE if obtener_motor() == "sqlite" else SQL_MYSQL
    with transaccion() as cursor:
        for tabla in ORDEN:
            cursor.execute(sql[tabla])
        migrar(cursor)


if __name__ == "__main__":
    crear_tablas()
    print("Base de datos preparada correctamente.")
