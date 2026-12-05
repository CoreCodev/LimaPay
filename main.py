import os

import flet as ft

from backend import qr_seguridad
from frontend.core.ui import logo
from frontend.tema.temas import ARCHIVO_FUENTE, DURACION, FUENTE, Color, Espacio, Medida, construir_tema
from frontend.views.historial_view import vista_historial
from frontend.views.inicio_view import vista_inicio
from frontend.views.login_view import vista_login
from frontend.views.pagar_view import vista_pagar
from frontend.views.perfil_view import vista_perfil
from frontend.views.recarga_view import vista_recarga
from frontend.views.recuperar_clave_view import vista_recuperar_clave
from frontend.views.registro_view import vista_registro
from frontend.views.rutas_view import vista_rutas

# Pantallas sin sesión: formulario centrado, sin menú.
VISTAS_PUBLICAS = {"login": vista_login, "registro": vista_registro, "recuperar": vista_recuperar_clave}
VISTAS_PRIVADAS = {"inicio": vista_inicio, "rutas": vista_rutas, "pagar": vista_pagar,
                   "historial": vista_historial, "perfil": vista_perfil, "recarga": vista_recarga}
# (ruta, etiqueta, icono, icono activo) del menú principal
MENU = [
    ("inicio", "Inicio", ft.Icons.HOME_OUTLINED, ft.Icons.HOME),
    ("rutas", "Rutas", ft.Icons.MAP_OUTLINED, ft.Icons.MAP),
    ("pagar", "Pagar", ft.Icons.QR_CODE_SCANNER_OUTLINED, ft.Icons.QR_CODE_SCANNER),
    ("historial", "Historial", ft.Icons.RECEIPT_LONG_OUTLINED, ft.Icons.RECEIPT_LONG),
    ("perfil", "Perfil", ft.Icons.PERSON_OUTLINE, ft.Icons.PERSON),
]
RUTAS_MENU = [ruta for ruta, *_ in MENU]


def main(pagina: ft.Page):
    pagina.title = "LimaPay"
    pagina.padding = 0
    pagina.fonts = {FUENTE: ARCHIVO_FUENTE}
    pagina.theme, pagina.dark_theme = construir_tema(oscuro=False), construir_tema(oscuro=True)
    pagina.theme_mode = ft.ThemeMode.DARK

    estado = {"ruta": "login", "sesion": None}

    def navegar(ruta: str, **cambios):
        estado.update(cambios, ruta=ruta)
        pintar()

    def al_elegir_menu(e):
        navegar(RUTAS_MENU[e.control.selected_index])

    def alternar_tema(e):
        oscuro = pagina.theme_mode == ft.ThemeMode.DARK
        pagina.theme_mode = ft.ThemeMode.LIGHT if oscuro else ft.ThemeMode.DARK
        pintar()  # vuelve a dibujar para cambiar el logo al de este tema

    # ---------- Barra superior ----------
    marca = ft.Row(spacing=Espacio.S)
    boton_tema = ft.IconButton(on_click=alternar_tema)
    # El semantics_label del icono da nombre accesible al botón (el tooltip no lo hace).
    boton_salir = ft.IconButton(icon=ft.Icon(ft.Icons.LOGOUT, semantics_label="Cerrar sesión"), tooltip="Cerrar sesión",
                                on_click=lambda e: navegar("login", sesion=None))
    pagina.appbar = ft.AppBar(title=marca, actions=[boton_tema, boton_salir],
                              actions_padding=ft.Padding.only(right=Espacio.S))

    # ---------- Menú: barra inferior en móvil, riel lateral desde tableta ----------
    barra = ft.NavigationBar(on_change=al_elegir_menu, destinations=[
        ft.NavigationBarDestination(icon=icono, selected_icon=activo, label=etiqueta)
        for _, etiqueta, icono, activo in MENU])
    riel = ft.NavigationRail(on_change=al_elegir_menu, label_type=ft.NavigationRailLabelType.ALL,
                             group_alignment=-1, destinations=[
        ft.NavigationRailDestination(icon=icono, selected_icon=activo, label=etiqueta)
        for _, etiqueta, icono, activo in MENU])
    separador_riel = ft.VerticalDivider(width=1)

    transicion = ft.AnimatedSwitcher(content=ft.Container(), duration=DURACION, reverse_duration=DURACION,
                                     transition=ft.AnimatedSwitcherTransition.FADE)
    area = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                     controls=[transicion])
    pagina.add(ft.Row(expand=True, spacing=0, vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                      controls=[riel, separador_riel, area]))

    def acomodar(e=None):
        """Ajusta menú y márgenes al ancho actual sin reconstruir la vista."""
        ancho = pagina.width or 0
        con_menu = estado["sesion"] is not None
        lateral = ancho >= Medida.TABLETA
        riel.visible = separador_riel.visible = con_menu and lateral
        pagina.navigation_bar = barra if con_menu and not lateral else None
        margen = Espacio.XXL if ancho >= Medida.ESCRITORIO else Espacio.XL if lateral else Espacio.L
        transicion.content.padding = ft.Padding.symmetric(horizontal=margen, vertical=Espacio.XL)
        pagina.update()

    def pintar():
        ruta, sesion = estado["ruta"], estado["sesion"]
        if sesion is None and ruta not in VISTAS_PUBLICAS:
            ruta = estado["ruta"] = "login"
        oscuro = pagina.theme_mode == ft.ThemeMode.DARK
        boton_tema.tooltip = "Usar tema claro" if oscuro else "Usar tema oscuro"
        boton_tema.icon = ft.Icon(ft.Icons.LIGHT_MODE_OUTLINED if oscuro else ft.Icons.DARK_MODE_OUTLINED,
                                  semantics_label=boton_tema.tooltip)
        boton_salir.visible = marca.visible = sesion is not None  # el login ya muestra la marca en grande
        marca.controls = [logo(pagina), ft.Text("LimaPay", theme_style=ft.TextThemeStyle.TITLE_LARGE)]

        # "recarga" no está en el menú: se resalta Inicio, desde donde se llega.
        indice = RUTAS_MENU.index(ruta) if ruta in RUTAS_MENU else 0
        barra.selected_index = riel.selected_index = indice

        publica = ruta in VISTAS_PUBLICAS
        vista = (VISTAS_PUBLICAS if publica else VISTAS_PRIVADAS)[ruta](pagina, sesion, navegar)
        # La clave por ruta hace que AnimatedSwitcher anime el cambio de pantalla.
        transicion.content = ft.Container(key=ruta, content=vista,
                                          max_width=Medida.ANCHO_FORM if publica else Medida.ANCHO_MAX)
        acomodar()

    pagina.on_resize = acomodar
    pintar()


if __name__ == "__main__":
    qr_seguridad._clave_secreta()  # falla al arrancar si falta QR_SECRET_KEY, no al primer pago
    # Modo web: Render (u otro host) indica el puerto en $PORT.
    ft.run(main, assets_dir="assets", view=ft.AppView.WEB_BROWSER,
           host="0.0.0.0", port=int(os.getenv("PORT", "8550")))
