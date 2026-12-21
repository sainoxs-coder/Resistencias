from resistencias.logica import (
    calcular_resistencia_4_franjas,
    corriente_desde_voltaje_resistencia,
    resistencia_desde_voltaje_corriente,
)

def test_rojo_rojo_marrón_oro():
    # 22 x 10 = 220 Ω ±5%
    r = calcular_resistencia_4_franjas("rojo", "rojo", "marrón", "oro")
    assert r["valor_ohmios"] == 220
    assert r["tolerancia_pct"] == 5
    assert r["minimo_ohmios"] == 209
    assert r["maximo_ohmios"] == 231

def test_ley_ohm():
    assert corriente_desde_voltaje_resistencia(24, 100) == 0.24
    assert resistencia_desde_voltaje_corriente(24, 0.24) == 100