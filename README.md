<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo.svg">
    <img src="assets/logo-claro.svg" alt="Logo de LimaPay" width="96">
  </picture>
</p>

<h1 align="center">LimaPay</h1>

Billetera digital para el transporte público de Lima. El pasajero recarga saldo, paga el pasaje escaneando el QR del bus (o escribiendo la placa) y revisa su historial de viajes y recargas.

Proyecto de portafolio: los pagos y recargas son simulados, no se mueve dinero real.

**Demo:** https://limapay-vmo2.onrender.com (la primera visita puede tardar ~1 minuto: el servidor gratuito se duerme cuando no se usa)

**Cuenta demo**

| DNI | Contraseña |
| --- | --- |
| `12345678` | `demo1234` |

Para pagar en la demo escribe una placa, por ejemplo `A1T-001` (Metropolitano) o `B2R-201` (Corredor Rojo).

## Capturas

| Móvil (oscuro) | Pago | Móvil (claro) |
| --- | --- | --- |
| ![Inicio en móvil](docs/inicio-movil.png) | ![Pago con código del bus](docs/pago-movil.png) | ![Inicio en tema claro](docs/inicio-claro.png) |

![Inicio en escritorio](docs/inicio-escritorio.png)

## Qué hace

- Registro e inicio de sesión con DNI; contraseñas guardadas con scrypt y sal aleatoria.
- Recarga de saldo (Yape, Plin, tarjeta o agente; simulados).
- Pago del pasaje: tarifa según operador y tipo de pasajero (General o Medio pasaje verificado).
- QR firmados con HMAC: un QR hecho a mano con la placa no es válido sin la clave del sistema.
- Historial de movimientos, rutas más usadas y alerta de saldo bajo.
- Recuperación de contraseña con pregunta de seguridad.
- Diseño responsive con tema oscuro y claro: barra inferior en móvil y menú lateral desde 768 px.

En la versión web la cámara no está disponible: se paga escribiendo la placa. El escaneo con cámara está pensado para la app móvil (`flet build apk`).

## Tecnologías

Python 3.14 · [Flet](https://flet.dev) (interfaz web, escritorio y móvil) · PostgreSQL (psycopg2) · OpenCV para leer los QR · tipografía [Lexend](https://www.lexend.com/) (licencia OFL, en `assets/fonts`).

## Ejecutar en local

1. Crea la base de datos y carga, en este orden:
   ```bash
   psql -d limapay -f database/schema.sql
   psql -d limapay -f database/migracion_v2.sql
   psql -d limapay -f database/demo_seed.sql   # cuenta demo (opcional)
   ```
2. Copia `.env.example` como `.env` y completa los valores. Para un Postgres local sin SSL usa `DB_SSLMODE=disable`.
3. Instala y ejecuta:
   ```bash
   python -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   python main.py        # abre http://localhost:8550
   ```
4. Pruebas: `pip install pytest && python -m pytest`

Para generar las imágenes QR de todos los buses: `python generador_qrs.py`.

## Estructura

```
main.py              Punto de entrada y navegación
backend/             Conexión a la BD, acceso a datos (pasajeros, transacciones) y firma de QR
frontend/tema/       Colores, espacios y tipografía (única fuente del diseño)
frontend/core/       Piezas de interfaz reutilizables (tarjetas, botones, campos)
frontend/views/      Pantallas (login, registro, inicio, pagar, recarga, historial, rutas, perfil)
frontend/components/ Avisos y fila de movimiento
assets/              Logo, iconos de la app web y fuente
database/            Esquema, migración y datos demo
tests/               Pruebas de contraseñas, QR, tarifas y recargas
```
