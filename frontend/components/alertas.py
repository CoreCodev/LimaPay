import flet as ft

from frontend.tema.temas import Color, Espacio, Medida

# tipo -> (fondo, texto, icono): el icono acompaña al color para no depender solo de él.
_ESTILOS = {
    "error": (Color.ERROR, Color.SOBRE_ERROR, ft.Icons.ERROR_OUTLINE),
    "exito": (Color.EXITO, Color.SOBRE_EXITO, ft.Icons.CHECK_CIRCLE_OUTLINE),
    "advertencia": (Color.PRIMARIO, Color.SOBRE_PRIMARIO, ft.Icons.WARNING_AMBER_ROUNDED),
}


def mostrar_aviso(pagina: ft.Page, mensaje: str, tipo: str = "error") -> None:
    fondo, texto, icono = _ESTILOS[tipo]
    pagina.show_dialog(ft.SnackBar(
        bgcolor=fondo,
        behavior=ft.SnackBarBehavior.FLOATING,
        width=min(Medida.ANCHO_FORM, (pagina.width or Medida.ANCHO_FORM) - 2 * Espacio.L),
        duration=ft.Duration(seconds=4),
        content=ft.Row(spacing=Espacio.M, controls=[
            ft.Icon(icono, color=texto),
            ft.Text(mensaje, color=texto, theme_style=ft.TextThemeStyle.LABEL_LARGE, expand=True),
        ]),
    ))
