"""Piezas de interfaz reutilizadas por todas las vistas. Toman colores y medidas del tema."""
import flet as ft

from frontend.tema.temas import Color, Espacio, Medida, Radio


def logo(pagina: ft.Page, alto: int = Medida.LOGO) -> ft.Image:
    oscuro = pagina.theme_mode == ft.ThemeMode.DARK
    return ft.Image(src="logo.svg" if oscuro else "logo-claro.svg", width=alto, height=alto,
                    semantics_label="Logo de LimaPay")


def titulo(texto: str, subtitulo: str | None = None) -> ft.Column:
    controles = [ft.Text(texto, theme_style=ft.TextThemeStyle.HEADLINE_SMALL)]
    if subtitulo:
        controles.append(ft.Text(subtitulo, theme_style=ft.TextThemeStyle.BODY_SMALL))
    return ft.Column(spacing=Espacio.XS, controls=controles)


def tarjeta(controles: list, titulo_seccion: str | None = None, espaciado: int = Espacio.L, **kwargs) -> ft.Container:
    if titulo_seccion:
        controles = [ft.Text(titulo_seccion, theme_style=ft.TextThemeStyle.TITLE_MEDIUM), *controles]
    return ft.Container(
        bgcolor=Color.TARJETA,
        border=ft.Border.all(1, Color.BORDE),
        border_radius=Radio.L,
        padding=Espacio.XL,
        content=ft.Column(spacing=espaciado, controls=controles,
                          horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        **kwargs,
    )


def campo_dni(**kwargs) -> ft.TextField:
    return ft.TextField(label="DNI", prefix_icon=ft.Icons.BADGE_OUTLINED, keyboard_type=ft.KeyboardType.NUMBER,
                        input_filter=ft.InputFilter(regex_string=r"^\d{0,8}$"), **kwargs)


def campo_clave(label: str = "Contraseña", **kwargs) -> ft.TextField:
    return ft.TextField(label=label, prefix_icon=ft.Icons.LOCK_OUTLINE, password=True,
                        can_reveal_password=True, **kwargs)


def limpiar_error(campo: ft.TextField) -> None:
    """Quita el error del campo en cuanto el usuario vuelve a escribir."""
    def al_cambiar(e):
        if campo.error:
            campo.error = None
            campo.update()
    campo.on_change = al_cambiar


def boton_primario(texto: str, al_pulsar, icono=None, secundario: bool = False) -> ft.Control:
    """Botón con estado de carga: se deshabilita y muestra un indicador mientras corre `al_pulsar`."""
    clase = ft.OutlinedButton if secundario else ft.FilledButton
    boton = clase(content=texto, icon=icono, height=Medida.TOQUE)

    async def manejar(e):
        pagina = e.page
        boton.disabled, boton.content, boton.icon = True, ft.ProgressRing(width=Medida.ICONO_PEQUENO, height=Medida.ICONO_PEQUENO, stroke_width=2), None
        pagina.update()
        try:
            await al_pulsar(e)
        finally:
            boton.disabled, boton.content, boton.icon = False, texto, icono
            pagina.update()

    boton.on_click = manejar
    return boton


def cargando() -> ft.Container:
    return ft.Container(padding=Espacio.XL, alignment=ft.Alignment.CENTER,
                        content=ft.ProgressRing(width=Medida.ICONO_GRANDE, height=Medida.ICONO_GRANDE, stroke_width=3))


def estado_vacio(icono, texto: str) -> ft.Container:
    return ft.Container(
        padding=Espacio.XXL, alignment=ft.Alignment.CENTER,
        content=ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=Espacio.S, controls=[
            ft.Icon(icono, size=Medida.ICONO_GRANDE, color=Color.TEXTO_SUAVE),
            ft.Text(texto, theme_style=ft.TextThemeStyle.BODY_SMALL, text_align=ft.TextAlign.CENTER),
        ]),
    )


def insignia(texto: str, color=Color.PRIMARIO, icono=None) -> ft.Container:
    """Etiqueta pequeña con fondo tenue del mismo color (estado, conteos)."""
    contenido = ft.Text(texto, theme_style=ft.TextThemeStyle.LABEL_MEDIUM, color=color)
    if icono:
        contenido = ft.Row(tight=True, spacing=Espacio.XS,
                           controls=[ft.Icon(icono, size=Medida.ICONO_PEQUENO, color=color), contenido])
    return ft.Container(content=contenido, bgcolor=ft.Colors.with_opacity(0.14, color),
                        border_radius=Radio.M, padding=ft.Padding.symmetric(horizontal=Espacio.M, vertical=Espacio.XS))


def placa_numero(numero: int) -> ft.Container:
    """Número sobre placa ámbar, como en la señalética de las rutas."""
    lado = Medida.TOQUE - Espacio.S
    return ft.Container(width=lado, height=lado, border_radius=Radio.M, bgcolor=Color.PRIMARIO,
                        alignment=ft.Alignment.CENTER,
                        content=ft.Text(str(numero), theme_style=ft.TextThemeStyle.TITLE_LARGE,
                                        color=Color.SOBRE_PRIMARIO))


def soles(monto: float, con_signo: bool = False) -> str:
    signo = ("+" if monto > 0 else "−") if con_signo else ""
    return f"{signo}S/ {abs(monto):.2f}"
