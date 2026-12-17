-- EcoTech · esquema final (SQLite) con campos de la Unidad 4
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS departamento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    descripcion TEXT
);
CREATE TABLE IF NOT EXISTS empleado (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    correo TEXT NOT NULL,
    direccion TEXT NOT NULL DEFAULT '',
    telefono TEXT NOT NULL DEFAULT '',
    fecha_inicio_contrato TEXT,
    salario REAL NOT NULL DEFAULT 0,
    departamento_id INTEGER REFERENCES departamento(id)
);
CREATE TABLE IF NOT EXISTS usuario (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    empleado_id INTEGER NOT NULL UNIQUE REFERENCES empleado(id),
    nombre_usuario TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    rol TEXT NOT NULL DEFAULT 'empleado'
);
CREATE TABLE IF NOT EXISTS indicador (
    codigo VARCHAR(10) NOT NULL,
    fecha CHAR(10) NOT NULL,
    valor REAL NOT NULL,
    PRIMARY KEY (codigo, fecha)
);
CREATE TABLE IF NOT EXISTS proyecto (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    descripcion TEXT NOT NULL DEFAULT '',
    fecha_inicio TEXT NOT NULL,
    estado TEXT NOT NULL DEFAULT 'activo'
);
CREATE TABLE IF NOT EXISTS empleado_proyecto (
    empleado_id INTEGER NOT NULL REFERENCES empleado(id),
    proyecto_id INTEGER NOT NULL REFERENCES proyecto(id),
    PRIMARY KEY (empleado_id, proyecto_id)
);
CREATE TABLE IF NOT EXISTS registro_tiempo (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    empleado_id INTEGER NOT NULL REFERENCES empleado(id),
    proyecto_id INTEGER NOT NULL REFERENCES proyecto(id),
    fecha TEXT NOT NULL,
    horas REAL NOT NULL,
    descripcion TEXT NOT NULL DEFAULT '',
    estado TEXT NOT NULL DEFAULT 'pendiente',
    motivo_rechazo TEXT NOT NULL DEFAULT '',
    revisado_por INTEGER,
    fecha_revision TEXT
);
