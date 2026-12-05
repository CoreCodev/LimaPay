import asyncio

import flet as ft

from backend.dao_transacciones import dao_transacciones
from frontend.core.ui import cargando, estado_vacio, insignia, placa_numero, tarjeta, titulo
from frontend.tema.temas import Color, Espacio, Radio


def _tarjeta_ruta(item: dict, puesto: int, maximo: int) -> ft.Container:
    return ft.Container(col={"md": 6}, content=tarjeta(espaciado=Espacio.M, controles=[
        ft.Row(spacing=Espacio.M, controls=[
            placa_numero(puesto),
            ft.Column(expand=True, spacing=0, controls=[
                ft.Text(item["codigo_ruta"], theme_style=ft.TextThemeStyle.TITLE_MEDIUM,
                        max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                ft.Text(item["estacion"], theme_style=ft.TextThemeStyle.BODY_SMALL,
                        max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
            ]),
            insignia(f"{item['total_viajes']} {'viaje' if item['total_viajes'] == 1 else 'viajes'}"),
        ]),
        ft.ProgressBar(value=item["total_viajes"] / maximo, color=Color.PRIMARIO, bgcolor=Color.ELEVADO,
                       bar_height=Espacio.S, border_radius=Radio.M),
    ]))


def vista_rutas(pagina: ft.Page, sesion: dict, navegar) -> ft.Control:
    grilla = ft.ResponsiveRow(spacing=Espacio.L, run_spacing=Espacio.L, controls=[cargando()])

    async def cargar_datos():
        rutas = await asyncio.to_thread(dao_transacciones.obtener_rutas_populares)
        maximo = max((r["total_viajes"] for r in rutas), default=1)
        grilla.controls = ([_tarjeta_ruta(r, i, maximo) for i, r in enumerate(rutas, start=1)]
                           or [estado_vacio(ft.Icons.MAP_OUTLINED, "Aún no hay viajes registrados.")])
        pagina.update()

    pagina.run_task(cargar_datos)

    return ft.Column(spacing=Espacio.XL, controls=[
        titulo("Rutas más usadas", "Las 5 combinaciones de ruta y paradero con más viajes."),
        grilla,
    ])
