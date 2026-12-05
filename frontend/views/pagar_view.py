import asyncio
import logging

import flet as ft
import flet_camera as fcam

from backend.dao_transacciones import dao_transacciones
from backend.qr_seguridad import generar_codigo_qr, validar_codigo_qr
from frontend.components.alertas import mostrar_aviso
from frontend.core.ui import boton_primario, limpiar_error, placa_numero, soles, tarjeta, titulo
from frontend.tema.temas import Color, Espacio, Medida, Radio

logger = logging.getLogger("limapay.pagar")

# shortcut: al escribir solo la placa no sabemos ruta ni paradero; se registran los primeros del catálogo.
# Si los buses llegan a tener ruta asignada en la BD, leerla de ahí.
RUTA_POR_DEFECTO = 1
ESTACION_POR_DEFECTO = 1
ANCHO_CAMARA, ALTO_CAMARA = 320, 280
PASOS = [
    "Busca el código en el letrero del bus.",
    "Escríbelo y toca «Pagar pasaje».",
    "Se descuenta la tarifa según tu tipo de pasajero.",
]


def _leer_qr(foto: bytes) -> str | None:
    import cv2
    import numpy as np
    imagen = cv2.imdecode(np.frombuffer(foto, dtype=np.uint8), cv2.IMREAD_COLOR)
    if imagen is None:
        return None
    detector = cv2.QRCodeDetector()
    texto, _, _ = detector.detectAndDecode(imagen)
    if not texto:
        texto, _, _ = detector.detectAndDecode(cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY))
    return texto or None


def vista_pagar(pagina: ft.Page, sesion: dict, navegar) -> ft.Control:
    campo_codigo = ft.TextField(label="Código del bus", prefix_icon=ft.Icons.DIRECTIONS_BUS_OUTLINED,
                                helper="Por ejemplo: A1T-001",
                                capitalization=ft.TextCapitalization.CHARACTERS)
    limpiar_error(campo_codigo)
    icono_resultado = ft.Icon(ft.Icons.CHECK_CIRCLE, size=Medida.ICONO_GRANDE)
    titulo_resultado = ft.Text(theme_style=ft.TextThemeStyle.TITLE_MEDIUM)
    detalle_resultado = ft.Text(theme_style=ft.TextThemeStyle.BODY_SMALL)
    panel_resultado = ft.Container(
        visible=False, padding=Espacio.L, border_radius=Radio.M,
        content=ft.Row(spacing=Espacio.M, controls=[
            icono_resultado, ft.Column(expand=True, spacing=Espacio.XS, controls=[titulo_resultado, detalle_resultado]),
        ]),
    )

    def mostrar_resultado(exito: bool, encabezado: str, detalle: str = ""):
        color = Color.EXITO if exito else Color.ERROR
        icono_resultado.icon = ft.Icons.CHECK_CIRCLE if exito else ft.Icons.ERROR_OUTLINE
        icono_resultado.color = titulo_resultado.color = color
        titulo_resultado.value, detalle_resultado.value = encabezado, detalle
        detalle_resultado.visible = bool(detalle)
        panel_resultado.bgcolor = ft.Colors.with_opacity(0.12, color)
        panel_resultado.visible = True

    async def pagar(contenido_qr: str):
        validacion = validar_codigo_qr(contenido_qr)
        if not validacion["valido"]:
            mostrar_resultado(False, validacion["mensaje"])
            return
        resultado = await asyncio.to_thread(
            dao_transacciones.procesar_pago, sesion["billetera_id"], validacion["placa"],
            validacion["ruta_id"], validacion["estacion_id"])
        if not resultado["status"]:
            mostrar_resultado(False, resultado.get("mensaje", "No se pudo procesar el pago"))
            return
        mostrar_resultado(True, resultado["mensaje"], f"Saldo restante: {soles(resultado['nuevo_saldo'])}")
        campo_codigo.value = ""
        if resultado.get("aviso_tarifa"):
            mostrar_aviso(pagina, resultado["aviso_tarifa"], "advertencia")
        elif resultado.get("saldo_bajo"):
            mostrar_aviso(pagina, "Tu saldo quedó bajo. Considera recargar.", "advertencia")

    async def pagar_con_codigo(e):
        contenido = (campo_codigo.value or "").strip()
        if not contenido:
            campo_codigo.error = "Escribe el código del bus"
            return
        if "|" not in contenido:  # solo la placa: se arma el código firmado
            contenido = generar_codigo_qr(contenido, RUTA_POR_DEFECTO, ESTACION_POR_DEFECTO)
        await pagar(contenido)

    boton_pagar = boton_primario("Pagar pasaje", pagar_con_codigo, ft.Icons.PAYMENTS_OUTLINED)
    campo_codigo.on_submit = lambda e: pagina.run_task(boton_pagar.on_click, e)
    controles = [campo_codigo, boton_pagar, panel_resultado]

    # El cliente web de Flet no trae la extensión de cámara: en web solo hay ingreso manual.
    if not pagina.web:
        controles = [*_seccion_camara(pagina, pagar, mostrar_resultado), ft.Divider(), *controles]

    return ft.Column(spacing=Espacio.XL, controls=[
        titulo("Pagar pasaje", "Escribe el código del bus para pagar tu viaje."),
        ft.ResponsiveRow(spacing=Espacio.XL, run_spacing=Espacio.XL, controls=[
            ft.Container(col={"md": 7}, content=tarjeta(controles)),
            ft.Container(col={"md": 5}, content=tarjeta(titulo_seccion="Cómo pagar", controles=[
                ft.Row(spacing=Espacio.M, controls=[
                    placa_numero(i), ft.Text(paso, theme_style=ft.TextThemeStyle.BODY_MEDIUM, expand=True)])
                for i, paso in enumerate(PASOS, start=1)
            ])),
        ]),
    ])


def _seccion_camara(pagina: ft.Page, pagar, mostrar_resultado) -> list:
    camara = fcam.Camera(width=ANCHO_CAMARA, height=ALTO_CAMARA, preview_enabled=True)
    estado = ft.Text("Iniciando cámara...", theme_style=ft.TextThemeStyle.BODY_SMALL)

    async def capturar(e):
        try:
            contenido = _leer_qr(await camara.take_picture())
        except Exception as ex:
            logger.warning(f"take_picture: {type(ex).__name__}: {ex}")
            contenido = None
        if not contenido:
            mostrar_resultado(False, "No se detectó un QR", "Acércate más o escribe el código del bus.")
            return
        await pagar(contenido)

    boton_capturar = boton_primario("Escanear QR", capturar, ft.Icons.QR_CODE_SCANNER)
    boton_capturar.disabled = True

    async def iniciar_camara():
        try:
            camaras = await camara.get_available_cameras()
            trasera = next((c for c in camaras if "back" in str(c).lower() or "rear" in str(c).lower()),
                           camaras[0] if camaras else None)
            await camara.initialize(description=trasera, resolution_preset=fcam.ResolutionPreset.HIGH)
            boton_capturar.disabled = False
            estado.value = "Apunta al QR del bus y escanéalo."
        except Exception as ex:
            logger.warning(f"Iniciar cámara: {type(ex).__name__}: {ex}")
            estado.value = "Cámara no disponible. Escribe el código del bus."
        pagina.update()

    pagina.run_task(iniciar_camara)
    return [ft.Container(content=camara, alignment=ft.Alignment.CENTER), estado, boton_capturar]
