import asyncio

import flet as ft

from backend.dao_pasajeros import dao_pasajeros
from frontend.components.alertas import mostrar_aviso
from frontend.core.ui import boton_primario, campo_clave, campo_dni, limpiar_error, tarjeta
from frontend.tema.temas import Espacio
from frontend.views.login_view import ERROR_DNI


def vista_recuperar_clave(pagina: ft.Page, sesion, navegar) -> ft.Control:
    campo_documento = campo_dni()
    limpiar_error(campo_documento)
    texto_pregunta = ft.Text(theme_style=ft.TextThemeStyle.TITLE_SMALL)
    campo_respuesta = ft.TextField(label="Tu respuesta", prefix_icon=ft.Icons.QUESTION_ANSWER_OUTLINED)
    campo_nueva = campo_clave("Nueva contraseña", helper="Mínimo 4 caracteres")

    async def buscar_cuenta(e):
        dni = campo_documento.value or ""
        if len(dni) != 8:
            campo_documento.error = ERROR_DNI
            return
        resultado = await asyncio.to_thread(dao_pasajeros.obtener_pregunta_seguridad, dni)
        if not resultado["status"]:
            campo_documento.error = resultado.get("mensaje", "No se encontró la cuenta")
            return
        texto_pregunta.value = resultado["pregunta_seguridad"]
        campo_documento.read_only = True
        paso_busqueda.visible, paso_restablecer.visible = False, True

    async def restablecer(e):
        resultado = await asyncio.to_thread(dao_pasajeros.restablecer_clave, campo_documento.value,
                                            campo_respuesta.value or "", campo_nueva.value or "")
        if not resultado["status"]:
            mostrar_aviso(pagina, resultado.get("mensaje", "No se pudo restablecer la contraseña"))
            return
        navegar("login")
        mostrar_aviso(pagina, resultado["mensaje"], "exito")

    paso_busqueda = boton_primario("Buscar cuenta", buscar_cuenta, ft.Icons.SEARCH)
    paso_restablecer = ft.Column(visible=False, spacing=Espacio.L,
                                 horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
        texto_pregunta, campo_respuesta, campo_nueva,
        boton_primario("Restablecer contraseña", restablecer, ft.Icons.LOCK_RESET),
    ])

    return ft.Column(spacing=Espacio.XL, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
        tarjeta(titulo_seccion="Recupera tu contraseña", controles=[
            ft.Text("Escribe tu DNI y responde tu pregunta de seguridad.", theme_style=ft.TextThemeStyle.BODY_SMALL),
            campo_documento, paso_busqueda, paso_restablecer,
        ]),
        ft.Row(alignment=ft.MainAxisAlignment.CENTER, controls=[
            ft.TextButton("Volver a iniciar sesión", icon=ft.Icons.ARROW_BACK, on_click=lambda e: navegar("login")),
        ]),
    ])
