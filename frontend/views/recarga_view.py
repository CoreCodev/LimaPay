import asyncio

import flet as ft

from backend.dao_transacciones import MONTO_MAXIMO_RECARGA, MONTO_MINIMO_RECARGA, dao_transacciones
from frontend.components.alertas import mostrar_aviso
from frontend.core.ui import boton_primario, cargando, limpiar_error, soles, tarjeta, titulo
from frontend.tema.temas import Color, Espacio, Medida, Radio

# Icono por nombre del método (tabla Metodos_Pago); los nuevos usan el genérico.
ICONOS_METODO = {
    "Yape": ft.Icons.PHONE_IPHONE,
    "Plin": ft.Icons.PHONE_ANDROID,
    "Tarjeta Visa/Mastercard": ft.Icons.CREDIT_CARD,
    "Agente Físico": ft.Icons.STOREFRONT_OUTLINED,
}


def _opcion_metodo(metodo: dict) -> ft.Container:
    return ft.Container(
        border=ft.Border.all(1, Color.BORDE), border_radius=Radio.M,
        padding=ft.Padding.only(left=Espacio.XS, right=Espacio.L),
        content=ft.Row(spacing=Espacio.XS, controls=[
            ft.Radio(value=str(metodo["id"]), label=metodo["nombre"], expand=True),
            ft.Icon(ICONOS_METODO.get(metodo["nombre"], ft.Icons.PAYMENTS_OUTLINED),
                    size=Medida.ICONO_PEQUENO, color=Color.TEXTO_SUAVE),
        ]),
    )


def vista_recarga(pagina: ft.Page, sesion: dict, navegar) -> ft.Control:
    campo_monto = ft.TextField(
        label="Monto", prefix="S/ ", prefix_icon=ft.Icons.ACCOUNT_BALANCE_WALLET_OUTLINED,
        helper=f"Entre S/ {MONTO_MINIMO_RECARGA} y S/ {MONTO_MAXIMO_RECARGA}",
        keyboard_type=ft.KeyboardType.NUMBER,
        input_filter=ft.InputFilter(regex_string=r"^\d*\.?\d{0,2}$"),
    )
    limpiar_error(campo_monto)
    grupo_metodos = ft.RadioGroup(content=cargando())
    texto_saldo = ft.Text("S/ --.--", theme_style=ft.TextThemeStyle.DISPLAY_SMALL)

    async def cargar_datos():
        metodos, info = await asyncio.gather(
            asyncio.to_thread(dao_transacciones.obtener_metodos_pago),
            asyncio.to_thread(dao_transacciones.obtener_saldo, sesion["billetera_id"]),
        )
        grupo_metodos.content = ft.Column(spacing=Espacio.S, controls=[_opcion_metodo(m) for m in metodos])
        grupo_metodos.value = str(metodos[0]["id"]) if metodos else None
        if info["saldo"] >= 0:  # -1 indica error al leer el saldo
            texto_saldo.value = soles(info["saldo"])
        pagina.update()

    pagina.run_task(cargar_datos)

    async def recargar(e):
        try:
            monto = float(campo_monto.value)
        except (TypeError, ValueError):
            monto = 0
        if not MONTO_MINIMO_RECARGA <= monto <= MONTO_MAXIMO_RECARGA:
            campo_monto.error = f"Ingresa un monto entre S/ {MONTO_MINIMO_RECARGA} y S/ {MONTO_MAXIMO_RECARGA}"
            return
        if not grupo_metodos.value:
            mostrar_aviso(pagina, "Elige un método de pago")
            return
        resultado = await asyncio.to_thread(dao_transacciones.recargar_saldo, sesion["billetera_id"],
                                            monto, int(grupo_metodos.value))
        if not resultado["status"]:
            mostrar_aviso(pagina, resultado.get("mensaje", "No se pudo recargar"))
            return
        campo_monto.value = ""
        texto_saldo.value = soles(resultado["nuevo_saldo"])
        mostrar_aviso(pagina, f"Recarga exitosa. Nuevo saldo: {soles(resultado['nuevo_saldo'])}", "exito")

    return ft.Column(spacing=Espacio.XL, controls=[
        titulo("Recargar saldo", "Los pagos son simulados: no se mueve dinero real."),
        ft.ResponsiveRow(spacing=Espacio.XL, run_spacing=Espacio.XL, controls=[
            ft.Container(col={"md": 5}, content=tarjeta(espaciado=Espacio.S, controles=[
                ft.Text("Saldo actual", theme_style=ft.TextThemeStyle.BODY_SMALL), texto_saldo,
            ])),
            ft.Container(col={"md": 7}, content=tarjeta([
                campo_monto,
                ft.Text("Método de pago", theme_style=ft.TextThemeStyle.LABEL_MEDIUM),
                grupo_metodos,
                boton_primario("Confirmar recarga", recargar, ft.Icons.ADD_CARD),
            ])),
        ]),
    ])
