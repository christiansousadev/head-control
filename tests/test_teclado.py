from head_control.permanencia import Keyboard, normalize
from head_control.arquivos import read_json
import pytest


def keyboard():
    return Keyboard(read_json("dados/exemplo/perfil.json"), "dados/exemplo/oi.jsonl")


def test_demo():
    app = keyboard()
    app.advance(5700)
    assert app.summary() == read_json("dados/esperados/sessao.json")


def test_repetir():
    app = keyboard()
    for t in (0, 800, 1700):
        app.select(t, (0.25, 0.25))
    assert app.value == "O"
    app.select(1800, (0.5, 0.5))
    app.select(2000, (0.5, 0.5))
    for t in (2100, 2900):
        app.select(t, (0.25, 0.25))
    assert app.value == "OO"


def test_perda_e_limites():
    app = keyboard()
    app.advance(1499)
    app.observe(1500, {"valida": False})
    app.observe(1900, {"valida": False})
    assert app.paused and not app.value
    assert normalize(-4, [-4, 0, 20], app.profile) == 0
    with pytest.raises(ValueError):
        normalize(1, [0, 0, 1], app.profile)
