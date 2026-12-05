import asyncio

import flet as ft

from backend.dao_pasajeros import dao_pasajeros
from frontend.components.alertas import mostrar_aviso
from frontend.core.ui import boton_primario, campo_clave, campo_dni, limpiar_error, tarjeta
from frontend.tema.temas import Espacio
from frontend.views.login_view import ERROR_DNI

PREGUNTAS_SEGURIDAD = [
    "¿Cuál es el nombre de tu primera mascota?",
    "¿Cuál es tu comida favorita?",
    "¿En qué distrito naciste?",
]
AVISO_MEDIO_PASAJE = ("Te pediremos un código institucional para verificar tu medio pasaje. "
                      "Hasta que se apruebe, pagarás tarifa General.")


def vista_registro(pagina: ft.Page, sesion, navegar) -> ft.Control:
    campo_nombre = ft.TextField(label="Nombre completo", prefix_icon=ft.Icons.PERSON_OUTLINE)
    campo_documento = campo_dni()
    campo_email = ft.TextField(label="Correo electrónico", prefix_icon=ft.Icons.EMAIL_OUTLINED,
                               keyboard_type=ft.KeyboardType.EMAIL)
    campo_contrasena = campo_clave(helper="Mínimo 4 caracteres")
    aviso_medio = ft.Text(AVISO_MEDIO_PASAJE, theme_style=ft.TextThemeStyle.BODY_SMALL, visible=False)

    def cambio_tipo(e):
        aviso_medio.visible = grupo_tipo.value == "Medio"

    grupo_tipo = ft.RadioGroup(value="General", on_change=cambio_tipo, content=ft.Row(wrap=True, controls=[
        ft.Radio(value="General", label="General"),
        ft.Radio(value="Medio", label="Medio pasaje"),
    ]))
    lista_preguntas = ft.Dropdown(label="Pregunta de seguridad", expand=True,
                                  options=[ft.DropdownOption(p) for p in PREGUNTAS_SEGURIDAD])
    campo_respuesta = ft.TextField(label="Respuesta secreta", prefix_icon=ft.Icons.QUESTION_ANSWER_OUTLINED)
    for campo in (campo_documento, campo_respuesta):
        limpiar_error(campo)

    async def registrar(e):
        if len(campo_documento.value or "") != 8:
            campo_documento.error = ERROR_DNI
            return
        if not lista_preguntas.value or not (campo_respuesta.value or "").strip():
            campo_respuesta.error = "Elige una pregunta y escribe tu respuesta"
            return
        resultado = await asyncio.to_thread(
            dao_pasajeros.registrar_pasajero,
            nombre=campo_nombre.value or "", dni=campo_documento.value, email=campo_email.value or "",
            clave=campo_contrasena.value or "", tipo_pasajero=grupo_tipo.value,
            pregunta_seguridad=lista_preguntas.value, respuesta_seguridad=campo_respuesta.value,
        )
        if not resultado["status"]:
            mostrar_aviso(pagina, resultado.get("mensaje", "No se pudo crear la cuenta"))
            return
        mensaje = "Cuenta creada. Ya puedes iniciar sesión."
        if resultado.get("requiere_verificacion"):
            mensaje += " Verifica tu medio pasaje desde tu perfil."
        navegar("login")
        mostrar_aviso(pagina, mensaje, "exito")

    return ft.Column(spacing=Espacio.XL, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, controls=[
        tarjeta(titulo_seccion="Crea tu cuenta", controles=[
            campo_nombre, campo_documento, campo_email, campo_contrasena,
            ft.Column(spacing=Espacio.XS, controls=[
                ft.Text("Tipo de pasajero", theme_style=ft.TextThemeStyle.LABEL_MEDIUM), grupo_tipo, aviso_medio,
            ]),
            ft.Row([lista_preguntas]), campo_respuesta,
            boton_primario("Crear cuenta", registrar, ft.Icons.PERSON_ADD_ALT),
        ]),
        ft.Row(alignment=ft.MainAxisAlignment.CENTER, wrap=True, controls=[
            ft.Text("¿Ya tienes cuenta?", theme_style=ft.TextThemeStyle.BODY_SMALL),
            ft.TextButton("Inicia sesión", on_click=lambda e: navegar("login")),
        ]),
    ])
