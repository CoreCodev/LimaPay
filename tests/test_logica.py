from backend.dao_transacciones import MONTO_MAXIMO_RECARGA, MONTO_MINIMO_RECARGA, DAOTransacciones, tarifa_efectiva
from frontend.core.ui import soles
from frontend.views.inicio_view import puntos_saldo


def test_puntos_saldo_reconstruye_el_saldo_hacia_atras():
    # Más reciente primero: pagó 3.20 y antes recargó 30 partiendo de 0.
    movimientos = [{"monto": -3.2}, {"monto": 30.0}]
    assert puntos_saldo(26.8, movimientos) == [0.0, 30.0, 26.8]
    assert puntos_saldo(10.0, []) == [10.0]


def test_recarga_rechaza_montos_fuera_de_rango_sin_tocar_la_bd():
    dao = DAOTransacciones()
    for monto in (0, MONTO_MINIMO_RECARGA - 0.01, MONTO_MAXIMO_RECARGA + 1):
        assert dao.recargar_saldo(1, monto, 1)["status"] is False


def test_formato_soles():
    assert soles(24.6) == "S/ 24.60"
    assert soles(-3.2, con_signo=True) == "−S/ 3.20"
    assert soles(20, con_signo=True) == "+S/ 20.00"


def test_medio_pasaje_sin_verificar_paga_general():
    assert tarifa_efectiva("Medio", True) == "Medio"
    for verificado in (False, None):  # dato ausente: nunca se concede medio pasaje
        assert tarifa_efectiva("Medio", verificado) == "General"
    assert tarifa_efectiva("General", True) == "General"
