import asyncio

import flet as ft

from backend.dao_pasajeros import dao_pasajeros
from frontend.components.alertas import mostrar_aviso
from frontend.core.ui import boton_primario, campo_clave, campo_dni, limpiar_error, logo, tarjeta
from frontend.tema.temas import Espacio, Medida

ERROR_DNI = "El DNI debe tener 8 dígitos"


def encabezado_marca(pagina: ft.Page, lema: str) -> ft.Column:
    return ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=Espacio.S, controls=[
        logo(pagina, Medida.LOGO_GRANDE),
        ft.Text("LimaPay", theme_style=ft.TextThemeStyle.HEADLINE_SMALL),
        ft.Text(lema, theme_style=ft.TextThemeStyle.BODY_SMALL, text_align=ft.TextAlign.CENTER),
    ])


def vista_login(pagina: ft.Page, sesion, navegar) -> ft.Control:
    campo_documento = campo_dni()
    campo_contrasena = campo_clave()
    for campo in (campo_documento, campo_contrasena):
        limpiar_error(campo)

    async def iniciar_sesion(e):
        dni = campo_documento.value or ""
        if len(dni) != 8:
            campo_documento.error = ERROR_DNI
            return
        resultado = await asyncio.to_thread(dao_pasajeros.iniciar_sesion, dni, campo_contrasena.value or "")
        if resultado["status"]:
            navegar("inicio", sesion=resultado)
        else:
            campo_contrasena.error = resultado.get("mensaje", "No se pudo iniciar sesión")

    boton = boton_primario("Iniciar sesión", iniciar_sesion, ft.Icons.LOGIN)
    campo_contrasena.on_submit = lambda e: pagina.run_task(boton.on_click, e)

    return ft.Column(spacing=Espacio.XL, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
        encabezado_marca(pagina, "Paga tu pasaje en Lima sin efectivo."),
        tarjeta(titulo_seccion="Inicia sesión", controles=[
            campo_documento,
            campo_contrasena,
            boton,
            ft.TextButton("¿Olvidaste tu contraseña?", on_click=lambda e: navegar("recuperar")),
        ]),
        ft.Row(alignment=ft.MainAxisAlignment.CENTER, wrap=True, controls=[
            ft.Text("¿No tienes cuenta?", theme_style=ft.TextThemeStyle.BODY_SMALL),
            ft.TextButton("Crear cuenta", on_click=lambda e: navegar("registro")),
        ]),
    ])
