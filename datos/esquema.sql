-- esquema de respawunsupport


CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_usuario TEXT NOT NULL UNIQUE,
    hash_clave BLOB NOT NULL,
    perfil TEXT NOT NULL CHECK (perfil IN ('Administrador','Operador')),
    activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0,1))
);
 
CREATE TABLE IF NOT EXISTS categorias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE,
    descripcion TEXT NOT NULL DEFAULT '',
    activa INTEGER NOT NULL DEFAULT 1 CHECK (activa IN (0,1))
);
 
CREATE TABLE IF NOT EXISTS solicitudes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    solicitante TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    categoria_id INTEGER NOT NULL REFERENCES categorias(id),
    fecha TEXT NOT NULL,
    prioridad TEXT NOT NULL CHECK (prioridad IN ('Baja','Media','Alta','Crítica')),
    estado TEXT NOT NULL DEFAULT 'Pendiente' CHECK (estado IN ('Pendiente','En proceso','Resuelta','Cerrada')),
    responsable_id INTEGER NULL REFERENCES usuarios(id),
    cancelada INTEGER NOT NULL DEFAULT 0 CHECK (cancelada IN (0,1))
);
 
CREATE TABLE IF NOT EXISTS historial (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    solicitud_id INTEGER NOT NULL REFERENCES solicitudes(id),
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
    accion TEXT NOT NULL,
    fecha_hora TEXT NOT NULL
);
 