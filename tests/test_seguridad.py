import pytest

from backend.dao_pasajeros import _hash, _verificar, DAOPasajeros, DEMO_DNI
from backend import qr_seguridad


def test_hash_scrypt_con_sal_y_verificacion():
    h1, h2 = _hash("demo1234"), _hash("demo1234")
    assert h1.startswith("scrypt$") and len(h1) <= 255
    assert h1 != h2  # sal aleatoria distinta en cada hash
    assert _verificar("demo1234", h1) and _verificar("demo1234", h2)
    assert not _verificar("otra", h1)


def test_verificar_rechaza_formatos_invalidos():
    import hashlib
    sha_antiguo = hashlib.sha256(b"demo1234").hexdigest()
    for guardado in (None, "", sha_antiguo, "scrypt$abc", "md5$00$00"):
        assert not _verificar("demo1234", guardado)


def test_qr_requiere_clave(monkeypatch):
    monkeypatch.delenv("QR_SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="QR_SECRET_KEY"):
        qr_seguridad.generar_codigo_qr("A1T-001", 1, 1)


def test_qr_firmado_y_validado(monkeypatch):
    monkeypatch.setenv("QR_SECRET_KEY", "clave-de-prueba")
    codigo = qr_seguridad.generar_codigo_qr("a1t-001", 2, 3)
    assert qr_seguridad.validar_codigo_qr(codigo)["valido"]
    assert not qr_seguridad.validar_codigo_qr(codigo[:-1] + "0" if codigo[-1] != "0" else codigo[:-1] + "1")["valido"]


def test_cuenta_demo_no_permite_restablecer_clave():
    r = DAOPasajeros().restablecer_clave(DEMO_DNI, "lima", "otra1234")
    assert r["status"] is False
