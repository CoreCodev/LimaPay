import asyncio

import flet as ft
import flet_charts as fc

from backend.dao_transacciones import dao_transacciones
from frontend.components.tarjeta_movimiento import fila_movimiento
from frontend.core.ui import cargando, estado_vacio, insignia, soles, tarjeta, titulo
from frontend.tema.temas import Color, Espacio, Medida

MOVIMIENTOS_VISIBLES = 5
MOVIMIENTOS_GRAFICO = 15
ALTO_GRAFICO = 72
COLUMNA_BOTON = {"xs": 6, "md": 12, "lg": 6}


def puntos_saldo(saldo_actual: float, movimientos: list) -> list[float]:
    """Saldo tras cada movimiento, del más antiguo al actual. `movimientos` viene del más reciente al más antiguo."""
    saldos = [saldo_actual]
    for movimiento in movimientos:
        saldos.append(saldos[-1] - movimiento["monto"])
    return [round(s, 2) for s in reversed(saldos)]


def vista_inicio(pagina: ft.Page, sesion: dict, navegar) -> ft.Control:
    billetera_id = sesion["billetera_id"]
    primer_nombre = (sesion.get("nombre") or "").split(" ")[0]

    texto_saldo = ft.Text("S/ --.--", theme_style=ft.TextThemeStyle.DISPLAY_SMALL)
    aviso_saldo_bajo = ft.Container(visible=False, content=insignia("Saldo bajo", icono=ft.Icons.WARNING_AMBER_ROUNDED))
    serie = fc.LineChartData(points=[], stroke_width=3, color=Color.PRIMARIO, curved=True,
                             below_line_bgcolor=ft.Colors.with_opacity(0.08, Color.PRIMARIO))
    grafico = ft.Container(height=ALTO_GRAFICO, visible=False, content=fc.LineChart(
        data_series=[serie], interactive=False, expand=True,
        border=ft.Border.all(0, ft.Colors.TRANSPARENT),
        left_axis=fc.ChartAxis(label_size=0), bottom_axis=fc.ChartAxis(label_size=0),
        horizontal_grid_lines=fc.ChartGridLines(width=0), vertical_grid_lines=fc.ChartGridLines(width=0),
    ))
    lista = ft.Column(spacing=0, controls=[cargando()])

    async def cargar_datos():
        info, movimientos = await asyncio.gather(
            asyncio.to_thread(dao_transacciones.obtener_saldo, billetera_id),
            asyncio.to_thread(dao_transacciones.obtener_historial, billetera_id, MOVIMIENTOS_GRAFICO),
        )
        if info["saldo"] >= 0:  # -1 indica error al leer el saldo
            texto_saldo.value = soles(info["saldo"])
            aviso_saldo_bajo.visible = info["saldo_bajo"]
            puntos = puntos_saldo(info["saldo"], movimientos)
            serie.points = [fc.LineChartDataPoint(x=i, y=y) for i, y in enumerate(puntos)]
            grafico.visible = len(puntos) > 2
        lista.controls = ([fila_movimiento(m) for m in movimientos[:MOVIMIENTOS_VISIBLES]]
                          or [estado_vacio(ft.Icons.RECEIPT_LONG_OUTLINED, "Aún no tienes movimientos.")])
        pagina.update()

    pagina.run_task(cargar_datos)

    tarjeta_saldo = tarjeta(espaciado=Espacio.M, controles=[
        ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
            ft.Text("Saldo disponible", theme_style=ft.TextThemeStyle.BODY_SMALL), aviso_saldo_bajo,
        ]),
        texto_saldo,
        grafico,
        # Lado a lado salvo en tableta, donde la columna es angosta.
        ft.ResponsiveRow(spacing=Espacio.M, run_spacing=Espacio.M, controls=[
            ft.FilledButton("Pagar", icon=ft.Icons.QR_CODE_SCANNER, col=COLUMNA_BOTON,
                            height=Medida.TOQUE, on_click=lambda e: navegar("pagar")),
            ft.OutlinedButton("Recargar", icon=ft.Icons.ADD_CARD, col=COLUMNA_BOTON,
                              height=Medida.TOQUE, on_click=lambda e: navegar("recarga")),
        ]),
    ])
    tarjeta_movimientos = tarjeta(titulo_seccion="Últimos movimientos", espaciado=Espacio.S, controles=[
        lista,
        ft.Row(alignment=ft.MainAxisAlignment.END, controls=[
            ft.TextButton("Ver historial", icon=ft.Icons.ARROW_FORWARD, on_click=lambda e: navegar("historial")),
        ]),
    ])

    return ft.Column(spacing=Espacio.XL, controls=[
        titulo(f"Hola, {primer_nombre}", "Tu saldo y tus últimos viajes."),
        ft.ResponsiveRow(spacing=Espacio.XL, run_spacing=Espacio.XL, controls=[
            ft.Container(col={"md": 6}, content=tarjeta_saldo),
            ft.Container(col={"md": 6}, content=tarjeta_movimientos),
        ]),
    ])
