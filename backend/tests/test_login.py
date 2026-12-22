import auth


def test_cinco_fallos_bloquean_solo_esa_ip(cliente_desde, entrar):
    atacante = cliente_desde("10.0.0.1")
    duena = cliente_desde("10.0.0.2")
    for _ in range(5):
        assert entrar(atacante, "mala") == 401
    assert entrar(atacante) == 429  # ni con la clave correcta
    assert entrar(duena) == 200


def test_login_correcto_reinicia_los_fallos(cliente, entrar):
    for _ in range(4):
        assert entrar(cliente, "mala") == 401
    assert entrar(cliente) == 200
    # Si no se hubiera reiniciado, el segundo de estos ya daría 429
    for _ in range(5):
        assert entrar(cliente, "mala") == 401
    assert entrar(cliente) == 429


def test_ip_vencida_se_borra_de_la_memoria(monkeypatch):
    ahora = 1000.0
    monkeypatch.setattr(auth.time, "monotonic", lambda: ahora)
    for _ in range(5):
        auth.registrar_fallo("10.0.0.1")
    assert auth.login_bloqueado("10.0.0.1")

    ahora += auth.VENTANA_SEGUNDOS + 1
    assert not auth.login_bloqueado("10.0.0.2")
    assert auth._fallos == {}


def test_en_render_usa_la_ip_de_cloudflare(cliente, entrar, monkeypatch):
    monkeypatch.setattr(auth, "EN_RENDER", True)
    # Cambiar X-Forwarded-For en cada intento no evita el bloqueo
    for i in range(5):
        cabeceras = {"CF-Connecting-IP": "203.0.113.1", "X-Forwarded-For": f"1.1.1.{i}"}
        assert entrar(cliente, "mala", cabeceras) == 401
    assert entrar(cliente, headers={"CF-Connecting-IP": "203.0.113.1"}) == 429
    assert entrar(cliente, headers={"CF-Connecting-IP": "203.0.113.2"}) == 200


def test_en_local_ignora_la_cabecera_de_cloudflare(cliente, entrar):
    for i in range(5):
        assert entrar(cliente, "mala", {"CF-Connecting-IP": f"203.0.113.{i}"}) == 401
    assert entrar(cliente) == 429
