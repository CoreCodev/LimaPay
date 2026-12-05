import flet as ft

from frontend.core.ui import soles
from frontend.tema.temas import Color, Espacio, Medida


def fila_movimiento(item: dict) -> ft.Container:
    """Un viaje (débito) o una recarga (ingreso) del historial."""
    es_ingreso = item["monto"] > 0
    return ft.Container(
        padding=ft.Padding.symmetric(vertical=Espacio.M),
        content=ft.Row(spacing=Espacio.M, controls=[
            ft.Container(
                width=Medida.TOQUE - Espacio.S, height=Medida.TOQUE - Espacio.S, border_radius=Medida.TOQUE,
                bgcolor=Color.ELEVADO, alignment=ft.Alignment.CENTER,
                content=ft.Icon(ft.Icons.ADD_CARD if es_ingreso else ft.Icons.DIRECTIONS_BUS_OUTLINED,
                                size=Medida.ICONO_PEQUENO, color=Color.EXITO if es_ingreso else Color.PRIMARIO),
            ),
            ft.Column(expand=True, spacing=0, controls=[
                ft.Text(item["ruta"], theme_style=ft.TextThemeStyle.TITLE_SMALL,
                        max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                ft.Text(item["origen"], theme_style=ft.TextThemeStyle.BODY_SMALL,
                        max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                ft.Text(item["fecha_hora"], theme_style=ft.TextThemeStyle.LABEL_SMALL, color=Color.TEXTO_SUAVE),
            ]),
            ft.Text(soles(item["monto"], con_signo=True), theme_style=ft.TextThemeStyle.TITLE_SMALL,
                    color=Color.EXITO if es_ingreso else Color.TEXTO),
        ]),
    )
