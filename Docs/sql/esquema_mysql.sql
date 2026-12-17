-- EcoTech · esquema final (MySQL / MariaDB) con campos de la Unidad 4
-- Crear antes la base:  CREATE DATABASE ecotech CHARACTER SET utf8mb4;  USE ecotech;
CREATE TABLE IF NOT EXISTS departamento (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,
    descripcion VARCHAR(255)
);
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
);
CREATE TABLE IF NOT EXISTS usuario (
    id INT PRIMARY KEY AUTO_INCREMENT,
    empleado_id INT NOT NULL UNIQUE,
    nombre_usuario VARCHAR(40) NOT NULL UNIQUE,
    password_hash VARCHAR(100) NOT NULL,
    rol VARCHAR(10) NOT NULL DEFAULT 'empleado',
    FOREIGN KEY (empleado_id) REFERENCES empleado(id)
);
CREATE TABLE IF NOT EXISTS indicador (
    codigo VARCHAR(10) NOT NULL,
    fecha CHAR(10) NOT NULL,
    valor DOUBLE NOT NULL,
    PRIMARY KEY (codigo, fecha)
);
CREATE TABLE IF NOT EXISTS proyecto (
    id INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,
    descripcion VARCHAR(255) NOT NULL DEFAULT '',
    fecha_inicio DATE NOT NULL,
    estado VARCHAR(10) NOT NULL DEFAULT 'activo'
);
CREATE TABLE IF NOT EXISTS empleado_proyecto (
    empleado_id INT NOT NULL,
    proyecto_id INT NOT NULL,
    PRIMARY KEY (empleado_id, proyecto_id),
    FOREIGN KEY (empleado_id) REFERENCES empleado(id),
    FOREIGN KEY (proyecto_id) REFERENCES proyecto(id)
);
CREATE TABLE IF NOT EXISTS registro_tiempo (
    id INT PRIMARY KEY AUTO_INCREMENT,
    empleado_id INT NOT NULL,
    proyecto_id INT NOT NULL,
    fecha DATE NOT NULL,
    horas DOUBLE NOT NULL,
    descripcion VARCHAR(255) NOT NULL DEFAULT '',
    estado VARCHAR(10) NOT NULL DEFAULT 'pendiente',
    motivo_rechazo VARCHAR(255) NOT NULL DEFAULT '',
    revisado_por INT NULL,
    fecha_revision DATE NULL,
    FOREIGN KEY (empleado_id) REFERENCES empleado(id),
    FOREIGN KEY (proyecto_id) REFERENCES proyecto(id)
);
