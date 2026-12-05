"""Fuente única del diseño de LimaPay ("Ámbar señalética"): colores, espacios, radios y tipografía.

Las vistas no usan hex ni tamaños sueltos: usan los roles de `Color` (que apuntan al tema activo)
y las constantes `Espacio`, `Radio` y `Medida`. El tema claro/oscuro se construye aquí.
"""
import flet as ft

FUENTE = "Lexend"
ARCHIVO_FUENTE = "fonts/Lexend.ttf"  # variable (wght 100-900), dentro de assets/

PALETAS = {
    "oscuro": {
        "fondo": "#111111", "tarjeta": "#1C1C1C", "elevado": "#262626",
        "borde": "#2E2E2E",     # separadores decorativos
        "contorno": "#737373",  # borde de campos: 3:1 sobre la tarjeta
        "primario": "#FBBF24", "sobre_primario": "#111111",
        "texto": "#FAFAFA", "texto_suave": "#A3A3A3",
        "exito": "#4ADE80", "error": "#F87171", "sobre_estado": "#111111",
    },
    "claro": {
        "fondo": "#FFFBEB", "tarjeta": "#FFFFFF", "elevado": "#F5F5F4",
        "borde": "#E7E5E4",
        "contorno": "#78716C",
        "primario": "#B45309", "sobre_primario": "#FFFFFF",
        "texto": "#171717", "texto_suave": "#57534E",
        "exito": "#15803D", "error": "#DC2626", "sobre_estado": "#FFFFFF",
    },
}


class Color:
    """Roles de color para las vistas; se resuelven con el tema activo."""
    FONDO = ft.Colors.SURFACE
    TARJETA = ft.Colors.SURFACE_CONTAINER
    ELEVADO = ft.Colors.SURFACE_CONTAINER_HIGH
    BORDE = ft.Colors.OUTLINE_VARIANT
    PRIMARIO = ft.Colors.PRIMARY
    SOBRE_PRIMARIO = ft.Colors.ON_PRIMARY
    TEXTO = ft.Colors.ON_SURFACE
    TEXTO_SUAVE = ft.Colors.ON_SURFACE_VARIANT
    EXITO = ft.Colors.TERTIARY  # ColorScheme no tiene "success": se guarda en tertiary
    SOBRE_EXITO = ft.Colors.ON_TERTIARY
    ERROR = ft.Colors.ERROR
    SOBRE_ERROR = ft.Colors.ON_ERROR


class Espacio:
    XS, S, M, L, XL, XXL = 4, 8, 12, 16, 24, 32


class Radio:
    M, L = 12, 16


class Medida:
    TOQUE = 48           # alto mínimo de botones y zonas táctiles
    ICONO_PEQUENO = 18
    ICONO = 24
    ICONO_GRANDE = 40
    LOGO = 32
    LOGO_GRANDE = 72
    ANCHO_MAX = 1080     # ancho máximo del contenido en escritorio
    ANCHO_FORM = 440     # formularios de acceso
    TABLETA = 768        # desde aquí: menú lateral en vez de barra inferior
    ESCRITORIO = 1024


DURACION = 180  # ms, transiciones


def _textos(p: dict) -> ft.TextTheme:
    def estilo(tamano, peso=ft.FontWeight.W_400, color=None):
        return ft.TextStyle(size=tamano, weight=peso, color=color or p["texto"], font_family=FUENTE)

    return ft.TextTheme(
        display_small=estilo(40, ft.FontWeight.W_700),
        headline_small=estilo(24, ft.FontWeight.W_600),
        title_large=estilo(20, ft.FontWeight.W_600),
        title_medium=estilo(16, ft.FontWeight.W_600),
        title_small=estilo(14, ft.FontWeight.W_600),
        body_large=estilo(16),
        body_medium=estilo(16),
        body_small=estilo(14, color=p["texto_suave"]),
        label_large=estilo(16, ft.FontWeight.W_600),
        label_medium=estilo(14, ft.FontWeight.W_500),
        label_small=estilo(12, ft.FontWeight.W_500),
    )


def construir_tema(oscuro: bool) -> ft.Theme:
    p = PALETAS["oscuro" if oscuro else "claro"]
    forma = ft.RoundedRectangleBorder(radius=Radio.M)
    return ft.Theme(
        font_family=FUENTE,
        scaffold_bgcolor=p["fondo"],
        color_scheme=ft.ColorScheme(
            primary=p["primario"], on_primary=p["sobre_primario"],
            # La barra y el riel de navegación pintan el indicador con secondary_container.
            secondary=p["primario"], on_secondary=p["sobre_primario"],
            secondary_container=p["primario"], on_secondary_container=p["sobre_primario"],
            tertiary=p["exito"], on_tertiary=p["sobre_estado"],
            error=p["error"], on_error=p["sobre_estado"],
            surface=p["fondo"], on_surface=p["texto"], on_surface_variant=p["texto_suave"],
            surface_container_lowest=p["fondo"], surface_container_low=p["tarjeta"],
            surface_container=p["tarjeta"], surface_container_high=p["elevado"],
            surface_container_highest=p["elevado"],
            outline=p["contorno"], outline_variant=p["borde"],
            inverse_surface=p["texto"], on_inverse_surface=p["fondo"],
            surface_tint=ft.Colors.TRANSPARENT, shadow=ft.Colors.TRANSPARENT,
        ),
        text_theme=_textos(p),
        appbar_theme=ft.AppBarTheme(bgcolor=p["fondo"], elevation=0, elevation_on_scroll=0),
        navigation_bar_theme=ft.NavigationBarTheme(
            bgcolor=p["tarjeta"], indicator_color=p["primario"], elevation=0,
            label_text_style=ft.TextStyle(size=12, weight=ft.FontWeight.W_600, color=p["texto"], font_family=FUENTE),
        ),
        navigation_rail_theme=ft.NavigationRailTheme(
            bgcolor=p["tarjeta"], indicator_color=p["primario"],
            selected_label_text_style=ft.TextStyle(size=12, weight=ft.FontWeight.W_600, color=p["texto"], font_family=FUENTE),
            unselected_label_text_style=ft.TextStyle(size=12, color=p["texto_suave"], font_family=FUENTE),
        ),
        input_decoration_theme=ft.InputDecorationTheme(
            border=ft.OutlineInputBorder(border_radius=Radio.M, side=ft.BorderSide(1, p["contorno"])),
        ),
        filled_button_theme=ft.FilledButtonTheme(style=ft.ButtonStyle(shape=forma)),
        outlined_button_theme=ft.OutlinedButtonTheme(
            style=ft.ButtonStyle(shape=forma, side=ft.BorderSide(1, p["contorno"]))),
        text_button_theme=ft.TextButtonTheme(style=ft.ButtonStyle(shape=forma)),
        divider_color=p["borde"],
        snackbar_theme=ft.SnackBarTheme(shape=ft.RoundedRectangleBorder(radius=Radio.M), elevation=0),
    )
