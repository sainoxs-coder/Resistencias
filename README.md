# Resistencias ⚡

Calculadora didáctica de resistencias de 4 franjas con Ley de Ohm y Potencia, hecha en Python (tkinter) y empaquetada como `.exe` para Windows 10/11.

![Captura](captura.png)

## Funciones

- Selección visual de las 4 franjas de color (dígito, dígito, multiplicador, tolerancia).
- Dibujo de la resistencia en dos vistas: original y con los colores aplicados.
- Valor nominal, tolerancia e intervalo mínimo/máximo (en Ω/kΩ/MΩ y en ohmios exactos).
- Cálculo automático de corriente (en mA/µA) y potencia disipada (en mW/µW).
- Aviso visual en rojo si la potencia disipada supera la potencia nominal.
- Modo bidireccional **V/I → R**: introduces Voltaje y Corriente y calcula la Resistencia.
- Formulario de repaso con las fórmulas de Ley de Ohm y Potencia.

## Uso

1. Descarga `Resistencias.exe` desde la sección **Releases**.
2. Ejecútalo (no requiere Python instalado).
3. Elige los colores de las 4 franjas. El programa calcula todo automáticamente.
4. Ajusta Voltaje (V) y Potencia Nominal (mW) según necesites.
5. Si quieres calcular R a partir de V e I, pulsa **Usar V/I → R**, escribe la corriente en mA y vuelve a **Volver a Colores** cuando quieras.

## Ejecutar desde código

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py