INSERT INTO categorias (nombre, descripcion, activa)
SELECT "Red", "Wi-Fi sin señal", 1 
WHERE NOT EXISTS (SELECT 1 FROM categorias WHERE nombre = "Red");

INSERT INTO solicitudes (solicitante, descripcion, categoria_id, fecha, prioridad, estado, responsable_id, cancelada)
SELECT "Test 1", "Conexión fallida",
    (SELECT id FROM categorias WHERE nombre = "Red"),
    '2026-12-14 22:22:22', 'Media', 'Pendiente', NULL, 0
WHERE NOT EXISTS (SELECT 1 FROM solicitudes WHERE solicitante = "Test 1" AND descripcion = "Conexión fallida");