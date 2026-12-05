import asyncio

import flet as ft

from backend.dao_transacciones import dao_transacciones
from frontend.components.tarjeta_movimiento import fila_movimiento
from frontend.core.ui import cargando, estado_vacio, tarjeta, titulo
from frontend.tema.temas import Espacio

LIMITE_HISTORIAL = 20


def vista_historial(pagina: ft.Page, sesion: dict, navegar) -> ft.Control:
    lista = ft.ResponsiveRow(spacing=Espacio.XL, run_spacing=0, controls=[cargando()])

    async def cargar_datos():
        movimientos = await asyncio.to_thread(dao_transacciones.obtener_historial,
                                              sesion["billetera_id"], LIMITE_HISTORIAL)
        lista.controls = ([ft.Container(col={"lg": 6}, content=fila_movimiento(m)) for m in movimientos]
                          or [estado_vacio(ft.Icons.RECEIPT_LONG_OUTLINED, "Aún no tienes movimientos.")])
        pagina.update()

    pagina.run_task(cargar_datos)

    return ft.Column(spacing=Espacio.XL, controls=[
        titulo("Historial", f"Tus últimos {LIMITE_HISTORIAL} viajes y recargas."),
        tarjeta([lista], espaciado=0),
    ])
