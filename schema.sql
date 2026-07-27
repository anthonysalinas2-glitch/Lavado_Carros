-- =====================================================================
-- schema.sql
-- Esquema de base de datos para el Sistema de Lavado de Carros
-- Basado en el diagrama ER: BDD_LAVADO_CARROS
-- Motor: MySQL 8+
-- =====================================================================

CREATE DATABASE IF NOT EXISTS lavado_carros
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE lavado_carros;

-- ---------------------------------------------------------------------
-- ROL
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS rol (
    id_rol       INT AUTO_INCREMENT PRIMARY KEY,
    nombre_rol   VARCHAR(80)  NOT NULL,
    permisos     TEXT,
    descripcion  TEXT
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- CARGO
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS cargo (
    id_cargo      INT AUTO_INCREMENT PRIMARY KEY,
    nombre_cargo  VARCHAR(100)   NOT NULL,
    descripcion   TEXT,
    salario_base  DECIMAL(10,2)  NOT NULL
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- EMPLEADO
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS empleado (
    id_empleado       INT AUTO_INCREMENT PRIMARY KEY,
    nombre            VARCHAR(100)   NOT NULL,
    apellido          VARCHAR(100)   NOT NULL,
    identidad         VARCHAR(20),
    telefono          VARCHAR(20),
    email             VARCHAR(150),
    fecha_contratacion DATE,
    salario           DECIMAL(10,2)  NOT NULL,
    estado            VARCHAR(20)    DEFAULT 'ACTIVO',
    id_cargo          INT            NOT NULL,
    CONSTRAINT fk_empleado_cargo FOREIGN KEY (id_cargo)
        REFERENCES cargo(id_cargo)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- USUARIO
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS usuario (
    id_usuario     INT AUTO_INCREMENT PRIMARY KEY,
    username       VARCHAR(80)   NOT NULL UNIQUE,
    password_hash  VARCHAR(255)  NOT NULL,
    fecha_creacion DATETIME      DEFAULT CURRENT_TIMESTAMP,
    ultimo_acceso  DATETIME,
    estado_activo  BOOLEAN       DEFAULT TRUE,
    id_rol         INT           NOT NULL,
    id_empleado    INT           NOT NULL,
    CONSTRAINT fk_usuario_rol FOREIGN KEY (id_rol)
        REFERENCES rol(id_rol)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_usuario_empleado FOREIGN KEY (id_empleado)
        REFERENCES empleado(id_empleado)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- AUDITORIA
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS auditoria (
    id_auditoria   INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario     INT NOT NULL,
    accion         VARCHAR(120) NOT NULL,
    tabla_afectada VARCHAR(120),
    fecha_hora     DATETIME DEFAULT CURRENT_TIMESTAMP,
    ip_address     VARCHAR(45),
    CONSTRAINT fk_auditoria_usuario FOREIGN KEY (id_usuario)
        REFERENCES usuario(id_usuario)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- CATEGORIA_SUMINISTRO
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS categoria_suministro (
    id_categoria     INT AUTO_INCREMENT PRIMARY KEY,
    nombre_categoria VARCHAR(100) NOT NULL,
    descripcion      TEXT
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- SUMINISTRO
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS suministro (
    id_suministro  INT AUTO_INCREMENT PRIMARY KEY,
    nombre         VARCHAR(120)   NOT NULL,
    descripcion    TEXT,
    unidad_medida  VARCHAR(30),
    stock_actual   DECIMAL(10,2)  NOT NULL DEFAULT 0,
    stock_minimo   DECIMAL(10,2)  NOT NULL DEFAULT 0,
    precio_unitario DECIMAL(10,2) NOT NULL,
    id_categoria   INT NOT NULL,
    CONSTRAINT fk_suministro_categoria FOREIGN KEY (id_categoria)
        REFERENCES categoria_suministro(id_categoria)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- SERVICIO
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS servicio (
    id_servicio      INT AUTO_INCREMENT PRIMARY KEY,
    nombre_servicio  VARCHAR(120)   NOT NULL,
    descripcion      TEXT,
    precio           DECIMAL(10,2)  NOT NULL,
    duracion_minutos INT,
    estado_activo    BOOLEAN DEFAULT TRUE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- USO_SUMINISTRO (servicio <-> suministro)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS uso_suministro (
    id_uso              INT AUTO_INCREMENT PRIMARY KEY,
    id_servicio         INT NOT NULL,
    id_suministro       INT NOT NULL,
    cantidad_requerida  DECIMAL(10,2) NOT NULL,
    CONSTRAINT fk_uso_servicio FOREIGN KEY (id_servicio)
        REFERENCES servicio(id_servicio)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_uso_suministro FOREIGN KEY (id_suministro)
        REFERENCES suministro(id_suministro)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- MOVIMIENTO_INVENTARIO
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS movimiento_inventario (
    id_movimiento   INT AUTO_INCREMENT PRIMARY KEY,
    id_suministro   INT NOT NULL,
    tipo_movimiento VARCHAR(20) NOT NULL,   -- ENTRADA / SALIDA
    cantidad        DECIMAL(10,2) NOT NULL,
    fecha_movimiento DATETIME DEFAULT CURRENT_TIMESTAMP,
    id_empleado     INT NOT NULL,
    observaciones   TEXT,
    CONSTRAINT fk_movimiento_suministro FOREIGN KEY (id_suministro)
        REFERENCES suministro(id_suministro)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_movimiento_empleado FOREIGN KEY (id_empleado)
        REFERENCES empleado(id_empleado)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- TURNO
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS turno (
    id_turno         INT AUTO_INCREMENT PRIMARY KEY,
    id_empleado      INT NOT NULL,
    fecha            DATE NOT NULL,
    hora_entrada     TIME,
    hora_salida      TIME,
    horas_trabajadas DECIMAL(5,2),
    CONSTRAINT fk_turno_empleado FOREIGN KEY (id_empleado)
        REFERENCES empleado(id_empleado)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- CLIENTE
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS cliente (
    id_cliente     INT AUTO_INCREMENT PRIMARY KEY,
    nombre         VARCHAR(100) NOT NULL,
    apellido       VARCHAR(100),
    telefono       VARCHAR(20),
    email          VARCHAR(150),
    direccion      VARCHAR(255),
    tipo_cliente   VARCHAR(50),
    fecha_registro DATE DEFAULT (CURRENT_DATE)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- FACTURA
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS factura (
    id_factura     INT AUTO_INCREMENT PRIMARY KEY,
    numero_factura VARCHAR(30) UNIQUE,
    fecha          DATETIME DEFAULT CURRENT_TIMESTAMP,
    subtotal       DECIMAL(10,2) NOT NULL DEFAULT 0,
    impuesto       DECIMAL(10,2) NOT NULL DEFAULT 0,
    total          DECIMAL(10,2) NOT NULL DEFAULT 0,
    metodo_pago    VARCHAR(50),
    estado         VARCHAR(20) DEFAULT 'PENDIENTE',
    id_cliente     INT NOT NULL,
    id_empleado    INT NOT NULL,
    CONSTRAINT fk_factura_cliente FOREIGN KEY (id_cliente)
        REFERENCES cliente(id_cliente)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_factura_empleado FOREIGN KEY (id_empleado)
        REFERENCES empleado(id_empleado)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- DETALLE_FACTURA
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS detalle_factura (
    id_detalle      INT AUTO_INCREMENT PRIMARY KEY,
    id_factura      INT NOT NULL,
    id_servicio     INT NOT NULL,
    cantidad        INT NOT NULL DEFAULT 1,
    precio_unitario DECIMAL(10,2) NOT NULL,
    subtotal        DECIMAL(10,2) NOT NULL,
    CONSTRAINT fk_detalle_factura FOREIGN KEY (id_factura)
        REFERENCES factura(id_factura)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_detalle_servicio FOREIGN KEY (id_servicio)
        REFERENCES servicio(id_servicio)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;
