# -*- coding: utf-8 -*-
"""
Lógica de cálculo de resistencias de 4 franjas y ley de Ohm.
Sin dependencias de interfaz: se puede testear por separado.
"""

DIGITOS = {
    "negro": 0, "marrón": 1, "rojo": 2, "naranja": 3,
    "amarillo": 4, "verde": 5, "azul": 6, "violeta": 7,
    "gris": 8, "blanco": 9,
}

MULTIPLICADORES = {
    "negro": 1, "marrón": 10, "rojo": 100, "naranja": 1_000,
    "amarillo": 10_000, "verde": 100_000, "azul": 1_000_000,
    "violeta": 10_000_000, "gris": 100_000_000,
    "blanco": 1_000_000_000,
    "oro": 0.1, "plata": 0.01,
}

TOLERANCIAS = {
    "marrón": 1, "rojo": 2, "verde": 0.5, "azul": 0.25,
    "violeta": 0.1, "gris": 0.05, "oro": 5, "plata": 10,
}

COLORES_FRANJA_1_2 = list(DIGITOS.keys())
COLORES_FRANJA_3 = list(MULTIPLICADORES.keys())
COLORES_FRANJA_4 = list(TOLERANCIAS.keys())

COLOR_HEX = {
    "negro": "#000000",
    "marrón": "#5C2E00",
    "rojo": "#E00000",
    "naranja": "#FF7F00",
    "amarillo": "#FFD700",
    "verde": "#00A000",
    "azul": "#0060C0",
    "violeta": "#8A2BE2",
    "gris": "#808080",
    "blanco": "#FFFFFF",
    "oro": "#D4AF37",
    "plata": "#C0C0C0",
}


def calcular_resistencia_4_franjas(c1, c2, c3, c4):
    if c1 not in DIGITOS or c2 not in DIGITOS:
        raise ValueError("Las franjas 1 y 2 deben ser colores de dígito.")
    if c3 not in MULTIPLICADORES:
        raise ValueError("La franja 3 debe ser un color multiplicador.")
    if c4 not in TOLERANCIAS:
        raise ValueError("La franja 4 debe ser un color de tolerancia.")

    valor = (DIGITOS[c1] * 10 + DIGITOS[c2]) * MULTIPLICADORES[c3]
    tol = TOLERANCIAS[c4]
    minimo = valor * (1 - tol / 100)
    maximo = valor * (1 + tol / 100)

    return {
        "valor_ohmios": valor,
        "tolerancia_pct": tol,
        "minimo_ohmios": minimo,
        "maximo_ohmios": maximo,
        "valor_formateado": formatear_ohmios(valor),
        "intervalo_formateado": f"{formatear_ohmios(minimo)}  –  {formatear_ohmios(maximo)}",
    }


def formatear_ohmios(valor):
    if valor >= 1_000_000:
        return f"{valor / 1_000_000:.3g} MΩ"
    if valor >= 1_000:
        return f"{valor / 1_000:.3g} kΩ"
    return f"{valor:.3g} Ω"


# ---------- Ley de Ohm y Potencia ----------

def corriente_desde_voltaje_resistencia(voltaje, resistencia):
    if resistencia == 0:
        raise ValueError("La resistencia no puede ser cero.")
    return voltaje / resistencia


def resistencia_desde_voltaje_corriente(voltaje, corriente):
    if corriente == 0:
        raise ValueError("La corriente no puede ser cero.")
    return voltaje / corriente


def potencia_desde_voltaje_resistencia(voltaje, resistencia):
    if resistencia == 0:
        raise ValueError("La resistencia no puede ser cero.")
    return (voltaje ** 2) / resistencia


def formatear_corriente(amperios):
    """Siempre en mA (o µA si es muy pequeña). Nunca A."""
    ma = amperios * 1000
    if abs(ma) < 1:
        return f"{ma * 1000:.3g} µA"
    if abs(ma) < 1_000_000:
        # Entero con puntos si es >= 1000, si no 3 cifras significativas
        if abs(ma) >= 1000:
            return f"{ma:,.3f} mA".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"{ma:.3g} mA"
    return f"{ma:.3g} mA"


def formatear_potencia(vatios):
    """Siempre en mW (o µW si es muy pequeña). Nunca W ni kW."""
    mw = vatios * 1000
    if abs(mw) < 1:
        return f"{mw * 1000:.3g} µW"
    if abs(mw) >= 1000:
        return f"{mw:,.3f} mW".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{mw:.3g} mW"