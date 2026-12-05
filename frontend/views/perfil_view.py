import asyncio

import flet as ft

from backend.dao_pasajeros import dao_pasajeros
from frontend.components.alertas import mostrar_aviso
from frontend.core.ui import boton_primario, campo_clave, cargando, insignia, limpiar_error, tarjeta, titulo
from frontend.tema.temas import Color, Espacio, Medida

COLOR_ESTADO = {"Pendiente": Color.PRIMARIO, "Aprobado": Color.EXITO, "Rechazado": Color.ERROR}


def _dato(icono, etiqueta: str, valor: str) -> ft.Row:
    return ft.Row(spacing=Espacio.M, controls=[
        ft.Icon(icono, size=Medida.ICONO_PEQUENO, color=Color.TEXTO_SUAVE),
        ft.Column(spacing=0, expand=True, controls=[
            ft.Text(etiqueta, theme_style=ft.TextThemeStyle.LABEL_SMALL, color=Color.TEXTO_SUAVE),
            ft.Text(valor, theme_style=ft.TextThemeStyle.BODY_MEDIUM, selectable=True),
        ]),
    ])


def vista_perfil(pagina: ft.Page, sesion: dict, navegar) -> ft.Control:
    pasajero_id, billetera_id = sesion["pasajero_id"], sesion["billetera_id"]

    datos = ft.Column(spacing=Espacio.L, controls=[cargando()])

    # ---------- Medio pasaje ----------
    estado_medio = ft.Container()
    campo_codigo = ft.TextField(label="Código institucional", prefix_icon=ft.Icons.SCHOOL_OUTLINED)
    limpiar_error(campo_codigo)

    async def refrescar_verificacion(verificado: bool):
        if verificado:
            estado_medio.content = insignia("Medio pasaje verificado", Color.EXITO, ft.Icons.VERIFIED_OUTLINED)
            puede_solicitar = False
        else:
            estado = (await asyncio.to_thread(dao_pasajeros.estado_verificacion, pasajero_id)).get("estado",
                                                                                                    "Sin solicitud")
            estado_medio.content = insignia(f"Verificación: {estado}", COLOR_ESTADO.get(estado, Color.TEXTO_SUAVE))
            puede_solicitar = estado != "Pendiente"
        campo_codigo.visible = boton_verificar.visible = puede_solicitar

    async def solicitar_verificacion(e):
        resultado = await asyncio.to_thread(dao_pasajeros.solicitar_verificacion_medio_pasaje,
                                            pasajero_id, campo_codigo.value or "")
        if not resultado["status"]:
            campo_codigo.error = resultado.get("mensaje", "No se pudo enviar la solicitud")
            return
        mostrar_aviso(pagina, resultado["mensaje"], "exito")
        await refrescar_verificacion(False)

    boton_verificar = boton_primario("Solicitar verificación", solicitar_verificacion, ft.Icons.SEND_OUTLINED)
    seccion_medio = tarjeta(titulo_seccion="Medio pasaje", visible=False,
                            controles=[estado_medio, campo_codigo, boton_verificar])

    # ---------- Alerta de saldo bajo ----------
    campo_umbral = ft.TextField(label="Avisarme cuando mi saldo baje de", prefix="S/ ",
                                prefix_icon=ft.Icons.NOTIFICATIONS_OUTLINED, keyboard_type=ft.KeyboardType.NUMBER,
                                input_filter=ft.InputFilter(regex_string=r"^\d*\.?\d{0,2}$"))
    limpiar_error(campo_umbral)

    async def guardar_umbral(e):
        try:
            umbral = float(campo_umbral.value)
        except (TypeError, ValueError):
            campo_umbral.error = "Ingresa un monto válido"
            return
        resultado = await asyncio.to_thread(dao_pasajeros.actualizar_umbral_alerta, billetera_id, umbral)
        mostrar_aviso(pagina, resultado["mensaje"], "exito" if resultado["status"] else "error")

    # ---------- Contraseña ----------
    campo_actual = campo_clave("Contraseña actual")
    campo_nueva = campo_clave("Nueva contraseña", helper="Mínimo 4 caracteres")

    async def cambiar_clave(e):
        resultado = await asyncio.to_thread(dao_pasajeros.cambiar_clave, pasajero_id,
                                            campo_actual.value or "", campo_nueva.value or "")
        if resultado["status"]:
            campo_actual.value = campo_nueva.value = ""
        mostrar_aviso(pagina, resultado["mensaje"], "exito" if resultado["status"] else "error")

    async def cargar_perfil():
        perfil = await asyncio.to_thread(dao_pasajeros.obtener_perfil, pasajero_id)
        if not perfil["status"]:
            datos.controls = [ft.Text("No se pudo cargar el perfil.", color=Color.ERROR)]
            pagina.update()
            return
        datos.controls = [
            ft.Row(spacing=Espacio.L, controls=[
                ft.CircleAvatar(radius=Medida.ICONO, bgcolor=Color.PRIMARIO, color=Color.SOBRE_PRIMARIO,
                                content=ft.Text(perfil["nombre"][:1].upper(), theme_style=ft.TextThemeStyle.TITLE_LARGE,
                                                color=Color.SOBRE_PRIMARIO)),
                ft.Column(spacing=Espacio.XS, expand=True, controls=[
                    ft.Text(perfil["nombre"], theme_style=ft.TextThemeStyle.TITLE_LARGE),
                    insignia(f"Pasajero {perfil['tipo_pasajero']}"),
                ]),
            ]),
            ft.Divider(),
            _dato(ft.Icons.BADGE_OUTLINED, "DNI", perfil["dni"]),
            _dato(ft.Icons.EMAIL_OUTLINED, "Correo", perfil["email"]),
        ]
        if perfil["tipo_pasajero"] == "Medio":
            seccion_medio.visible = True
            await refrescar_verificacion(perfil["medio_pasaje_verificado"])
        campo_umbral.value = f"{perfil['umbral_alerta']:.2f}"
        pagina.update()

    pagina.run_task(cargar_perfil)

    columna = {"md": 6}
    return ft.Column(spacing=Espacio.XL, controls=[
        titulo("Mi perfil", "Tus datos, alertas y seguridad."),
        ft.ResponsiveRow(spacing=Espacio.XL, run_spacing=Espacio.XL, controls=[
            ft.Column(col=columna, spacing=Espacio.XL, controls=[tarjeta(controles=[datos]), seccion_medio]),
            ft.Column(col=columna, spacing=Espacio.XL, controls=[
                tarjeta(titulo_seccion="Alerta de saldo bajo", controles=[
                    campo_umbral, boton_primario("Guardar alerta", guardar_umbral, ft.Icons.SAVE_OUTLINED)]),
                tarjeta(titulo_seccion="Cambiar contraseña", controles=[
                    campo_actual, campo_nueva, boton_primario("Cambiar contraseña", cambiar_clave, ft.Icons.LOCK_RESET)]),
            ]),
        ]),
    ])
