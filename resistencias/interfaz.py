# -*- coding: utf-8 -*-
"""Interfaz tkinter v1.0: escala mini (mA y mW), sin notación científica."""

import tkinter as tk
from tkinter import ttk, messagebox

from .logica import (
    COLOR_HEX, COLORES_FRANJA_1_2, COLORES_FRANJA_3, COLORES_FRANJA_4,
    calcular_resistencia_4_franjas, corriente_desde_voltaje_resistencia,
    resistencia_desde_voltaje_corriente, formatear_corriente,
    formatear_ohmios, potencia_desde_voltaje_resistencia,
    formatear_potencia,
)


def _cap(color):
    return color.capitalize()


def _fmt_ohm_exacto(valor):
    if valor >= 1:
        return f"{valor:,.0f} Ω".replace(",", ".")
    return f"{valor:g} Ω"


def _fmt_mw(valor_w):
    """Convierte W a texto en mW (o µW si < 1 mW), con puntos de miles."""
    mw = valor_w * 1000
    if abs(mw) < 1:
        return f"{mw * 1000:.3g} µW"
    if abs(mw) >= 1000:
        return f"{mw:,.3f} mW".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{mw:.3g} mW"


def _texto_potencia(p_disipada_w, p_nominal_mw):
    """Ambas en la misma escala mini (mW/µW)."""
    p_disp_txt = _fmt_mw(p_disipada_w)
    p_nom_txt = ""
    alerta = False
    if p_nominal_mw is not None:
        if p_nominal_mw >= 1000:
            nom_txt = f"{p_nominal_mw:,.3f} mW".replace(",", "X").replace(".", ",").replace("X", ".")
        else:
            nom_txt = f"{p_nominal_mw:.3g} mW"
        p_nom_txt = f"  (nominal {nom_txt})"
        alerta = (p_disipada_w * 1000) > p_nominal_mw

    if alerta:
        return (
            f"⚠️ Potencia disipada: {p_disp_txt}{p_nom_txt} — ¡EXCEDE LA NOMINAL!",
            True,
        )
    return (f"Potencia disipada: {p_disp_txt}{p_nom_txt}", False)


class AppResistencias(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Resistencias — Cálculo de 4 franjas")
        self.geometry("1100x960")
        self.resizable(False, False)
        self._ultimo_valor = None
        self._modo = "colores"
        self._configurar_estilos()
        self._construir_ui()

    def _configurar_estilos(self):
        style = ttk.Style(self)
        style.configure("TLabelframe.Label",
                        font=("Segoe UI", 12, "bold"),
                        foreground="#0b4f8a")

    def _construir_ui(self):
        fuente_base = ("Segoe UI", 12, "bold")
        fuente_res = ("Segoe UI", 15, "bold")
        fuente_form = ("Consolas", 18, "bold")
        fuente_nota = ("Consolas", 13, "bold")

        # ===== 1. RESISTENCIA 1 =====
        self.canvas = tk.Canvas(self, width=1060, height=150, bg="#f5f5f5",
                                highlightthickness=1, highlightbackground="#ccc")
        self.canvas.pack(pady=8, padx=20, anchor="w")
        self._dibujar_resistencia(self.canvas, centro_x=530, colorear=False)

        # ===== 2. COLORES =====
        self.frame_colores = ttk.LabelFrame(self, text="Colores de las franjas (modo Colores)")
        self.frame_colores.pack(fill="x", padx=20, pady=4)

        self.vars_color = []
        self.combos_color = []
        etiquetas = ["F1 (díg.)", "F2 (díg.)", "F3 (mult.)", "F4 (toler.)"]
        listas = [COLORES_FRANJA_1_2, COLORES_FRANJA_1_2,
                  COLORES_FRANJA_3, COLORES_FRANJA_4]
        por_defecto = ["marrón", "negro", "rojo", "oro"]

        for i, (etq, lista, defecto) in enumerate(zip(etiquetas, listas, por_defecto)):
            ttk.Label(self.frame_colores, text=etq, font=fuente_base)\
                .grid(row=0, column=i*2, sticky="w", padx=(12, 4), pady=6)
            var = tk.StringVar(value=_cap(defecto))
            self.vars_color.append(var)
            combo = ttk.Combobox(self.frame_colores, textvariable=var,
                                 values=[_cap(c) for c in lista],
                                 state="readonly", width=13, font=fuente_base)
            combo.grid(row=0, column=i*2 + 1, padx=(0, 12), pady=6)
            combo.bind("<<ComboboxSelected>>", lambda e: self._cambio_color())
            self.combos_color.append(combo)

        # ===== 3. RESULTADOS =====
        frame_res = ttk.LabelFrame(self, text="Resultados")
        frame_res.pack(fill="x", padx=20, pady=4)

        self.lbl_valor = ttk.Label(frame_res, text="—", font=fuente_res)
        self.lbl_valor.pack(anchor="w", padx=12, pady=3)
        self.lbl_tol = ttk.Label(frame_res, text="—", font=fuente_base)
        self.lbl_tol.pack(anchor="w", padx=12, pady=1)
        self.lbl_intervalo = ttk.Label(frame_res, text="—", font=fuente_base)
        self.lbl_intervalo.pack(anchor="w", padx=12, pady=1)

        # ===== 4. LEY DE OHM Y POTENCIA =====
        frame_calc = ttk.LabelFrame(self, text="Ley de Ohm y Potencia (calculado)")
        frame_calc.pack(fill="x", padx=20, pady=4)

        self.lbl_ohm = ttk.Label(frame_calc, text="—", font=fuente_res, foreground="#0055aa")
        self.lbl_ohm.pack(anchor="w", padx=12, pady=2)
        self.lbl_pot = ttk.Label(frame_calc, text="—", font=fuente_res, foreground="#0055aa")
        self.lbl_pot.pack(anchor="w", padx=12, pady=2)

        # ===== 5. RESISTENCIA 2 =====
        self.canvas2 = tk.Canvas(self, width=1060, height=150, bg="#f5f5f5",
                                 highlightthickness=1, highlightbackground="#ccc")
        self.canvas2.pack(pady=8, padx=20, anchor="w")
        self._dibujar_resistencia(self.canvas2, centro_x=530, colorear=True)

        # ===== 6. ENTRADAS V/I Y MODO =====
        frame_vi = ttk.LabelFrame(self, text="Datos de Entrada y Modo")
        frame_vi.pack(fill="x", padx=20, pady=4)

        ttk.Label(frame_vi, text="Voltaje (V):", font=fuente_base)\
            .grid(row=0, column=0, padx=10, pady=6, sticky="w")
        self.var_voltaje = tk.StringVar(value="24")
        self.entry_v = ttk.Entry(frame_vi, textvariable=self.var_voltaje,
                                 width=10, font=fuente_base)
        self.entry_v.grid(row=0, column=1, padx=6)
        self.entry_v.bind("<Return>", lambda e: self._actualizar_corriente_auto())
        self.entry_v.bind("<KeyRelease>", lambda e: self._actualizar_corriente_auto())

        ttk.Label(frame_vi, text="Corriente (mA):", font=fuente_base)\
            .grid(row=0, column=2, padx=10, pady=6, sticky="w")
        self.var_corriente = tk.StringVar()
        self.entry_i = ttk.Entry(frame_vi, textvariable=self.var_corriente,
                                 width=10, font=fuente_base, state="disabled")
        self.entry_i.grid(row=0, column=3, padx=6)
        self.entry_i.bind("<Return>", lambda e: self._calc_resistencia())
        self.entry_i.bind("<KeyRelease>", lambda e: self._calc_resistencia_auto())

        self.btn_vi = tk.Button(frame_vi, text="Usar V/I → R", font=fuente_base,
                                bg="#d9d9d9", fg="black", relief="raised", bd=2,
                                command=self._cambiar_a_modo_vi)
        self.btn_vi.grid(row=0, column=4, padx=12)

        self.btn_col = tk.Button(frame_vi, text="Volver a Colores", font=fuente_base,
                                 bg="#2ecc71", fg="white", relief="raised", bd=2,
                                 command=self._cambiar_a_modo_colores)
        self.btn_col.grid(row=0, column=5, padx=12)

        ttk.Label(frame_vi, text="Potencia Nominal (mW):", font=fuente_base)\
            .grid(row=1, column=0, padx=10, pady=6, sticky="w")
        self.var_potencia = tk.StringVar(value="250")
        self.entry_p = ttk.Entry(frame_vi, textvariable=self.var_potencia,
                                 width=10, font=fuente_base)
        self.entry_p.grid(row=1, column=1, padx=6)
        self.entry_p.bind("<KeyRelease>", lambda e: self._actualizar_potencia())

        # ===== 7. FORMULARIO DE REPASO =====
        frame_form = ttk.LabelFrame(self, text="Formulario de Repaso")
        frame_form.pack(fill="x", padx=20, pady=4)

        f_principales = (
            "Ley de Ohm:\n"
            "V = I · R            I = V / R            R = V / I\n\n"
            "Potencia:\n"
            "P = V · I            P = I² · R           P = V² / R"
        )
        lbl_princ = tk.Label(frame_form, text=f_principales, justify="center",
                             font=fuente_form, fg="#0b2e4f", bg="#eef4fa",
                             padx=12, pady=10)
        lbl_princ.pack(fill="x", expand=True, padx=10, pady=(8, 2))

        lbl_nota = tk.Label(frame_form,
                            text="Nota: si P disipada > P nominal, la resistencia se sobrecalienta.",
                            justify="center", font=fuente_nota,
                            fg="#7a2a2a", bg="#eef4fa", padx=12, pady=4)
        lbl_nota.pack(fill="x", padx=10, pady=(0, 8))

        self._actualizar_botones()
        self._cambio_color()

    def _dibujar_resistencia(self, canvas, centro_x=530, colorear=False):
        c = canvas
        c.delete("all")
        ancho = 460
        x1 = centro_x - ancho // 2
        x2 = centro_x + ancho // 2
        c.create_line(x1 - 120, 75, x1, 75, width=7, fill="#888")
        c.create_line(x2, 75, x2 + 120, 75, width=7, fill="#888")
        c.create_oval(x1 - 12, 42, x1 + 12, 108, fill="#b0b0b0", outline="#808080", width=2)
        c.create_oval(x2 - 12, 42, x2 + 12, 108, fill="#b0b0b0", outline="#808080", width=2)
        c.create_rectangle(x1, 40, x2, 110, fill="#E8D8B0", outline="#8a7a5a", width=2)
        franjas = []
        for x in [x1 + 70, x1 + 145, x1 + 220, x2 - 70]:
            fid = c.create_rectangle(x - 14, 45, x + 14, 105,
                                     fill="", outline="#444", width=1)
            franjas.append(fid)
        if colorear:
            self.franjas_ids2 = franjas
        else:
            self.franjas_ids = franjas

    def _actualizar_botones(self):
        if self._modo == "vi":
            self.btn_vi.config(bg="#2ecc71", fg="white")
            self.btn_col.config(bg="#d9d9d9", fg="black")
        else:
            self.btn_col.config(bg="#2ecc71", fg="white")
            self.btn_vi.config(bg="#d9d9d9", fg="black")

    def _cambiar_a_modo_vi(self):
        self._modo = "vi"
        for c in self.combos_color:
            c.config(state="disabled")
        self.entry_i.config(state="normal")
        self.entry_i.focus_set()
        self._actualizar_botones()
        if self.var_corriente.get().strip():
            self._calc_resistencia_auto()

    def _cambiar_a_modo_colores(self):
        self._modo = "colores"
        for c in self.combos_color:
            c.config(state="readonly")
        self.var_corriente.set("")
        self.entry_i.config(state="disabled")
        self._actualizar_botones()
        self._cambio_color()

    def _cambio_color(self):
        if self._modo != "colores":
            return
        c1, c2, c3, c4 = [v.get().lower() for v in self.vars_color]
        for fid, color in zip(self.franjas_ids, [c1, c2, c3, c4]):
            self.canvas.itemconfig(fid, fill=COLOR_HEX[color])
        for fid, color in zip(self.franjas_ids2, [c1, c2, c3, c4]):
            self.canvas2.itemconfig(fid, fill=COLOR_HEX[color])
        try:
            res = calcular_resistencia_4_franjas(c1, c2, c3, c4)
            valor = res["valor_ohmios"]
            self.lbl_valor.config(text=f"Valor: {res['valor_formateado']}  ({_fmt_ohm_exacto(valor)})")
            self.lbl_tol.config(text=f"Tolerancia: ±{res['tolerancia_pct']}%")
            min_o, max_o = res["minimo_ohmios"], res["maximo_ohmios"]
            self.lbl_intervalo.config(
                text=(f"Intervalo: {_fmt_ohm_exacto(min_o)} – {_fmt_ohm_exacto(max_o)}  "
                      f"({formatear_ohmios(min_o)} – {formatear_ohmios(max_o)})")
            )
            self._ultimo_valor = valor
            self._actualizar_corriente_auto()
            self._actualizar_potencia()
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _texto_corriente(self, v, i):
        return (f"Corriente: {formatear_corriente(i)}  "
                f"({v:g} V / {formatear_ohmios(self._ultimo_valor)})")

    def _actualizar_corriente_auto(self):
        try:
            v_txt = self.var_voltaje.get().replace(",", ".").strip()
            if not v_txt or self._ultimo_valor is None:
                self.lbl_ohm.config(text="—")
                return
            v = float(v_txt)
            i = corriente_desde_voltaje_resistencia(v, self._ultimo_valor)
            self.lbl_ohm.config(text=self._texto_corriente(v, i))
            self._actualizar_potencia()
        except ValueError:
            self.lbl_ohm.config(text="—")

    def _actualizar_potencia(self):
        try:
            v_txt = self.var_voltaje.get().replace(",", ".").strip()
            if not v_txt or self._ultimo_valor is None:
                self.lbl_pot.config(text="—")
                return
            v = float(v_txt)
            p = potencia_desde_voltaje_resistencia(v, self._ultimo_valor)

            p_nom_mw = None
            p_nom_txt = self.var_potencia.get().replace(",", ".").strip()
            if p_nom_txt:
                try:
                    p_nom_mw = float(p_nom_txt)
                except ValueError:
                    p_nom_mw = None

            texto, alerta = _texto_potencia(p, p_nom_mw)
            self.lbl_pot.config(
                text=texto,
                foreground="#cc0000" if alerta else "#0055aa"
            )
        except ValueError:
            self.lbl_pot.config(text="—")

    def _leer_float(self, var, nombre_campo):
        txt = var.get().replace(",", ".").strip()
        if not txt:
            raise ValueError(f"Falta rellenar el campo '{nombre_campo}'.")
        try:
            return float(txt)
        except ValueError:
            raise ValueError(f"El campo '{nombre_campo}' debe ser un número (ej. 24 o 0.5).")

    def _calc_resistencia_auto(self):
        txt = self.var_corriente.get().replace(",", ".").strip()
        if not txt:
            return
        try:
            v = self._leer_float(self.var_voltaje, "Voltaje")
            i_ma = float(txt)        # el campo está en mA
            if i_ma == 0:
                return
            i_a = i_ma / 1000.0
            r = resistencia_desde_voltaje_corriente(v, i_a)
            self.lbl_valor.config(
                text=f"Valor (por V/I): {formatear_ohmios(r)}  ({_fmt_ohm_exacto(r)})"
            )
            self.lbl_tol.config(text="Tolerancia: — (calculada por V/I)")
            self.lbl_intervalo.config(text="Intervalo: —")
            self._ultimo_valor = r

            p = potencia_desde_voltaje_resistencia(v, r)
            p_nom_mw = None
            p_nom_txt = self.var_potencia.get().replace(",", ".").strip()
            if p_nom_txt:
                try:
                    p_nom_mw = float(p_nom_txt)
                except ValueError:
                    p_nom_mw = None

            texto, alerta = _texto_potencia(p, p_nom_mw)
            self.lbl_pot.config(
                text=texto,
                foreground="#cc0000" if alerta else "#0055aa"
            )
            self.lbl_ohm.config(
                text=f"Corriente: {formatear_corriente(i_a)}  ({v:g} V / {formatear_ohmios(r)})"
            )
        except Exception:
            pass

    def _calc_resistencia(self):
        try:
            v = self._leer_float(self.var_voltaje, "Voltaje")
            i_ma = self._leer_float(self.var_corriente, "Corriente")
            if i_ma == 0:
                raise ValueError("La corriente no puede ser cero.")
            self._calc_resistencia_auto()
        except Exception as e:
            messagebox.showwarning("Aviso", str(e))