INSERT INTO categorias (nombre, descripcion, activa)
SELECT "Red", "Wi-Fi sin señal", 1 
WHERE NOT EXISTS (SELECT 1 FROM categorias WHERE nombre = "Red");

INSERT INTO solicitudes (solicitante, descripcion, categoria_id, fecha, prioridad, estado, responsable_id, cancelada)
SELECT "Test 1", "Conexión fallida",
    (SELECT id FROM categorias WHERE nombre = "Red"),
    '2026-12-14 22:22:22', 'Media', 'Pendiente', NULL, 0
WHERE NOT EXISTS (SELECT 1 FROM solicitudes WHERE solicitante = "Test 1" AND descripcion = "Conexión fallida");

INSERT INTO categorias (nombre, descripcion, activa)
SELECT 'PC gamer', 'Hardware y rendimiento de computadores', 1
WHERE NOT EXISTS (
    SELECT 1 FROM categorias WHERE nombre = 'PC gamer'
);

INSERT INTO categorias (nombre, descripcion, activa)
SELECT 'Periféricos', 'Teclados, mouse y otros accesorios', 1
WHERE NOT EXISTS (
    SELECT 1 FROM categorias WHERE nombre = 'Periféricos'
);

INSERT INTO categorias (nombre, descripcion, activa)
SELECT 'Cuentas', 'Acceso y recuperación de cuentas', 1
WHERE NOT EXISTS (
    SELECT 1 FROM categorias WHERE nombre = 'Cuentas'
);

INSERT INTO solicitudes (
    solicitante, descripcion, categoria_id, fecha,
    prioridad, estado, responsable_id, cancelada
)
SELECT 'Test 1', 'Conexión fallida',
       (SELECT id FROM categorias WHERE nombre = 'Red'),
       '2026-12-14 22:22:22', 'Media', 'Pendiente', NULL, 0
WHERE NOT EXISTS (
    SELECT 1 FROM solicitudes
    WHERE solicitante = 'Test 1' AND descripcion = 'Conexión fallida'
);

INSERT INTO solicitudes (
    solicitante, descripcion, categoria_id, fecha,
    prioridad, estado, responsable_id, cancelada
)
SELECT 'Test 2', 'Teclado sin respuesta',
       (SELECT id FROM categorias WHERE nombre = 'Periféricos'),
       '2026-12-14 22:25:00', 'Alta', 'En proceso',
       (SELECT id FROM usuarios WHERE nombre_usuario = 'operador'), 0
WHERE NOT EXISTS (
    SELECT 1 FROM solicitudes
    WHERE solicitante = 'Test 2' AND descripcion = 'Teclado sin respuesta'
);

INSERT INTO solicitudes (
    solicitante, descripcion, categoria_id, fecha,
    prioridad, estado, responsable_id, cancelada
)
SELECT 'Test 3', 'Cuenta bloqueada',
       (SELECT id FROM categorias WHERE nombre = 'Cuentas'),
       '2026-12-14 22:30:00', 'Crítica', 'Resuelta',
       (SELECT id FROM usuarios WHERE nombre_usuario = 'operador'), 0
WHERE NOT EXISTS (
    SELECT 1 FROM solicitudes
    WHERE solicitante = 'Test 3' AND descripcion = 'Cuenta bloqueada'
);

INSERT INTO solicitudes (
    solicitante, descripcion, categoria_id, fecha,
    prioridad, estado, responsable_id, cancelada
)
SELECT 'Test 4', 'Equipo sin imagen',
       (SELECT id FROM categorias WHERE nombre = 'PC gamer'),
       '2026-12-14 22:40:00', 'Alta', 'Cerrada',
       (SELECT id FROM usuarios WHERE nombre_usuario = 'operador'), 0
WHERE NOT EXISTS (
    SELECT 1 FROM solicitudes
    WHERE solicitante = 'Test 4' AND descripcion = 'Equipo sin imagen'
);

INSERT INTO solicitudes (
    solicitante, descripcion, categoria_id, fecha,
    prioridad, estado, responsable_id, cancelada
)
SELECT 'Test 5', 'Aviso duplicado de conectividad',
       (SELECT id FROM categorias WHERE nombre = 'Red'),
       '2026-12-14 22:55:00', 'Baja', 'Pendiente', NULL, 1
WHERE NOT EXISTS (
    SELECT 1 FROM solicitudes
    WHERE solicitante = 'Test 5' AND descripcion = 'Aviso duplicado de conectividad'
);


WITH eventos (solicitante, descripcion, actor, accion, fecha_hora) AS (
    VALUES
        ('Test 1', 'Conexión fallida', 'operador', 'Creada', '2026-12-14 22:22:22'),

        ('Test 2', 'Teclado sin respuesta', 'operador', 'Creada', '2026-12-14 22:25:00'),
        ('Test 2', 'Teclado sin respuesta', 'operador', 'Responsable asignado', '2026-12-14 22:26:00'),
        ('Test 2', 'Teclado sin respuesta', 'operador', 'Estado: Pendiente -> En proceso', '2026-12-14 22:27:00'),

        ('Test 3', 'Cuenta bloqueada', 'operador', 'Creada', '2026-12-14 22:30:00'),
        ('Test 3', 'Cuenta bloqueada', 'operador', 'Responsable asignado', '2026-12-14 22:31:00'),
        ('Test 3', 'Cuenta bloqueada', 'operador', 'Estado: Pendiente -> En proceso', '2026-12-14 22:32:00'),
        ('Test 3', 'Cuenta bloqueada', 'operador', 'Estado: En proceso -> Resuelta', '2026-12-14 22:36:00'),

        ('Test 4', 'Equipo sin imagen', 'operador', 'Creada', '2026-12-14 22:40:00'),
        ('Test 4', 'Equipo sin imagen', 'operador', 'Responsable asignado', '2026-12-14 22:41:00'),
        ('Test 4', 'Equipo sin imagen', 'operador', 'Estado: Pendiente -> En proceso', '2026-12-14 22:42:00'),
        ('Test 4', 'Equipo sin imagen', 'operador', 'Estado: En proceso -> Resuelta', '2026-12-14 22:48:00'),
        ('Test 4', 'Equipo sin imagen', 'operador', 'Estado: Resuelta -> Cerrada', '2026-12-14 22:52:00'),

        ('Test 5', 'Aviso duplicado de conectividad', 'operador', 'Creada', '2026-12-14 22:55:00'),
        ('Test 5', 'Aviso duplicado de conectividad', 'admin', 'Cancelada', '2026-12-14 22:56:00')
),
registros AS (
    SELECT
        (SELECT s.id FROM solicitudes AS s
         WHERE s.solicitante = e.solicitante AND s.descripcion = e.descripcion) AS solicitud_id,
        (SELECT u.id FROM usuarios AS u WHERE u.nombre_usuario = e.actor) AS usuario_id,
        e.accion,
        e.fecha_hora
    FROM eventos AS e
)
INSERT INTO historial (solicitud_id, usuario_id, accion, fecha_hora)
SELECT r.solicitud_id, r.usuario_id, r.accion, r.fecha_hora
FROM registros AS r
WHERE NOT EXISTS (
    SELECT 1 FROM historial AS h
    WHERE h.solicitud_id = r.solicitud_id
      AND h.accion = r.accion
      AND h.fecha_hora = r.fecha_hora
)
ORDER BY r.fecha_hora;