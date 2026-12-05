-- Cuenta demo para probar la app (ejecutar después de schema.sql y migracion_v2.sql).
-- DNI: 12345678 · Contraseña: demo1234 · Respuesta de seguridad: lima
-- Los hashes usan el formato scrypt$sal$hash de backend/dao_pasajeros.py.

INSERT INTO Pasajeros (dni, nombre, email, clave, tipo_pasajero, medio_pasaje_verificado,
                       pregunta_seguridad, respuesta_seguridad)
VALUES ('12345678', 'Usuario Demo', 'demo@limapay.pe',
        'scrypt$bf8bfc2ddd48ee0dba55612e212dd2f4$a7d245186a4f9d6eaf4423ac917069adda3097e72ef43c7974ffe92363b6284e',
        'General', TRUE, '¿En qué ciudad naciste?',
        'scrypt$8c77791bea39efab8fb16ef016f35f73$e7aefb3ed1311fdbac842438be0212fb49d5c53222d5002f88a47d81764d9ff5');

INSERT INTO Billeteras (pasajero_id, saldo_actual, estado_activa)
SELECT id, 24.60, TRUE FROM Pasajeros WHERE dni = '12345678';

-- Historial: una recarga de S/ 30 y dos viajes (3.20 + 2.20) => saldo 24.60
INSERT INTO Recargas (billetera_id, metodo_pago_id, monto_ingresado, fecha_hora)
SELECT b.id, 1, 30.00, CURRENT_TIMESTAMP - INTERVAL '3 days'
FROM Billeteras b JOIN Pasajeros p ON p.id = b.pasajero_id WHERE p.dni = '12345678';

INSERT INTO Viajes (billetera_id, bus_id, ruta_id, tarifa_id, estacion_origen_id, fecha_hora)
SELECT b.id, bus.id, r.id, t.id, e.id, CURRENT_TIMESTAMP - INTERVAL '2 days'
FROM Billeteras b JOIN Pasajeros p ON p.id = b.pasajero_id,
     Buses bus, Rutas r, Tarifas t, Estaciones_Paraderos e
WHERE p.dni = '12345678' AND bus.placa = 'A1T-001' AND r.codigo_ruta = 'Expreso 1'
  AND t.tipo_pasajero = 'General - Metropolitano' AND e.nombre = 'Estación Central';

INSERT INTO Viajes (billetera_id, bus_id, ruta_id, tarifa_id, estacion_origen_id, fecha_hora)
SELECT b.id, bus.id, r.id, t.id, e.id, CURRENT_TIMESTAMP - INTERVAL '1 day'
FROM Billeteras b JOIN Pasajeros p ON p.id = b.pasajero_id,
     Buses bus, Rutas r, Tarifas t, Estaciones_Paraderos e
WHERE p.dni = '12345678' AND bus.placa = 'B2R-201' AND r.codigo_ruta = 'Servicio 201'
  AND t.tipo_pasajero = 'General - Corredores' AND e.nombre = 'Paradero Óvalo Huarochirí (Rojo)';
