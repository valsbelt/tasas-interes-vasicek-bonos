"""
modelo_tasas.py
---------------
Modelación estocástica de tasas de interés con el modelo de Vasicek (1977)
y valuación de bonos de renta fija.

Etapas:
  1. Estimación de parámetros (a, b, sigma) por máxima verosimilitud
     exacta, equivalente a MCO sobre la discretización AR(1).
  2. Pronóstico de la tasa con simulación Monte Carlo (abanico de
     escenarios) y momentos analíticos.
  3. Precio de bonos cupón cero en forma cerrada y curva de rendimiento
     implícita; validación del precio con Monte Carlo.
  4. Valuación de bonos con cupón: precio, rendimiento al vencimiento
     (YTM), duración de Macaulay y modificada, y convexidad.
  5. Análisis de sensibilidad ante choques paralelos de tasas.
  6. Tasa real ex post mediante la ecuación de Fisher.

Uso:
    python src/modelo_tasas.py
    python src/modelo_tasas.py --lambda_riesgo 0.1 --n_sim 20000

Salidas:
    resultados/*.csv   tablas numéricas
    figures/*.png      gráficas del análisis
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import optimize, stats

from estilo import (CIRUELA, CHICLE, FRAMBUESA, GRIS, PALO_ROSA, ROSA, RUBOR,
                    VINO, aplicar_estilo)

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "data"
FIGURAS = RAIZ / "figures"
RESULTADOS = RAIZ / "resultados"
DT = 1 / 12
SEMILLA = 11


# ---------------------------------------------------------------------------
# 1. Estimación
# ---------------------------------------------------------------------------
def estimar_vasicek(r: np.ndarray, dt: float = DT) -> dict:
    """
    La solución exacta de Vasicek implica r_{t+1} = alpha + beta r_t + e_t,
    e_t ~ N(0, s_e^2). MCO sobre esta regresión es el estimador de máxima
    verosimilitud condicional. Después se recuperan los parámetros:
        a = -ln(beta)/dt,  b = alpha/(1-beta),
        sigma = s_e * sqrt(2a / (1 - beta^2))
    """
    x, y = r[:-1], r[1:]
    reg = stats.linregress(x, y)
    alpha, beta = reg.intercept, reg.slope
    resid = y - (alpha + beta * x)
    s_e = np.sqrt(resid @ resid / (len(y) - 2))
    a = -np.log(beta) / dt
    b = alpha / (1 - beta)
    sigma = s_e * np.sqrt(2 * a / (1 - beta**2))
    # Log-verosimilitud y R^2 para diagnóstico
    loglik = stats.norm.logpdf(resid, 0, s_e).sum()
    return {"a": a, "b": b, "sigma": sigma, "alpha": alpha, "beta": beta,
            "se_beta": reg.stderr, "r2": reg.rvalue**2, "loglik": loglik,
            "vida_media_anios": np.log(2) / a, "resid": resid}


# ---------------------------------------------------------------------------
# 2. Simulación y momentos
# ---------------------------------------------------------------------------
def simular(r0, a, b, sigma, anios, n_sim, dt=DT, rng=None):
    """Trayectorias con la transición exacta (sin error de discretización)."""
    rng = rng or np.random.default_rng(SEMILLA)
    pasos = int(round(anios / dt))
    e = np.exp(-a * dt)
    desv = sigma * np.sqrt((1 - e**2) / (2 * a))
    r = np.empty((n_sim, pasos + 1))
    r[:, 0] = r0
    z = rng.standard_normal((n_sim, pasos))
    for t in range(pasos):
        r[:, t + 1] = r[:, t] * e + b * (1 - e) + desv * z[:, t]
    return r


def momentos(r0, a, b, sigma, t):
    media = b + (r0 - b) * np.exp(-a * t)
    var = sigma**2 / (2 * a) * (1 - np.exp(-2 * a * t))
    return media, np.sqrt(var)


# ---------------------------------------------------------------------------
# 3. Bonos cupón cero y curva
# ---------------------------------------------------------------------------
def precio_cupon_cero(r, tau, a, b, sigma, lam=0.0):
    """
    P(t, T) = A(tau) exp(-B(tau) r),  tau = T - t
    B = (1 - e^{-a tau}) / a
    A = exp[(b* - sigma^2/(2a^2)) (B - tau) - sigma^2 B^2 / (4a)]
    con b* = b - lambda*sigma/a (nivel bajo la medida neutral al riesgo).
    """
    tau = np.asarray(tau, dtype=float)
    b_q = b - lam * sigma / a
    B = (1 - np.exp(-a * tau)) / a
    lnA = (b_q - sigma**2 / (2 * a**2)) * (B - tau) - sigma**2 * B**2 / (4 * a)
    return np.exp(lnA - B * r)


def rendimiento_cupon_cero(r, tau, a, b, sigma, lam=0.0):
    tau = np.asarray(tau, dtype=float)
    return -np.log(precio_cupon_cero(r, tau, a, b, sigma, lam)) / tau


def precio_mc_cupon_cero(r0, tau, a, b, sigma, n_sim, lam=0.0):
    """E^Q[exp(-∫ r ds)] aproximado con regla del trapecio."""
    b_q = b - lam * sigma / a
    tray = simular(r0, a, b_q, sigma, tau, n_sim, dt=1 / 52)
    integral = (tray[:, :-1] + tray[:, 1:]).sum(axis=1) * (1 / 52) / 2
    desc = np.exp(-integral)
    return desc.mean(), desc.std(ddof=1) / np.sqrt(n_sim)


# ---------------------------------------------------------------------------
# 4. Bonos con cupón
# ---------------------------------------------------------------------------
def flujos_bono(plazo, cupon, freq, nominal=100):
    t = np.arange(1, int(plazo * freq) + 1) / freq
    cf = np.full(len(t), nominal * cupon / freq)
    cf[-1] += nominal
    return t, cf


def analizar_bono(fila, r0, a, b, sigma, lam):
    t, cf = flujos_bono(fila.plazo_anios, fila.tasa_cupon_anual, fila.frecuencia_cupon, fila.valor_nominal)
    precio = float(cf @ precio_cupon_cero(r0, t, a, b, sigma, lam))
    f = fila.frecuencia_cupon
    # YTM con capitalización semestral: precio = sum cf / (1 + y/f)^(f t)
    ytm = optimize.brentq(lambda y: cf @ (1 + y / f) ** (-f * t) - precio, -0.5, 1.0)
    vp = cf * (1 + ytm / f) ** (-f * t)
    mac = float(t @ vp / precio)
    mod = mac / (1 + ytm / f)
    conv = float((vp * t * (t + 1 / f)).sum() / (precio * (1 + ytm / f) ** 2))
    return {"bono": fila.bono, "plazo": fila.plazo_anios, "cupon_%": fila.tasa_cupon_anual * 100,
            "precio": precio, "ytm_%": ytm * 100, "duracion_macaulay": mac,
            "duracion_modificada": mod, "convexidad": conv, "DV01": mod * precio / 10_000}


def sensibilidad(fila, ytm, precio):
    """Cambio de precio ante choques paralelos de rendimiento."""
    t, cf = flujos_bono(fila.plazo_anios, fila.tasa_cupon_anual, fila.frecuencia_cupon, fila.valor_nominal)
    f = fila.frecuencia_cupon
    pr = lambda y: cf @ (1 + y / f) ** (-f * t)
    vp = cf * (1 + ytm / f) ** (-f * t)
    mod = (t @ vp / precio) / (1 + ytm / f)
    conv = (vp * t * (t + 1 / f)).sum() / (precio * (1 + ytm / f) ** 2)
    choques = np.linspace(-0.03, 0.03, 61)
    exacto = np.array([pr(ytm + d) for d in choques])
    dur = precio * (1 - mod * choques)
    dur_conv = precio * (1 - mod * choques + 0.5 * conv * choques**2)
    return choques, exacto, dur, dur_conv


# ---------------------------------------------------------------------------
# 5. Gráficas
# ---------------------------------------------------------------------------
def pct(v, _=None):
    return f"{v:.1%}"


def graficar(serie, est, fan, fechas_fut, curvas, mc_tabla, sens, bono_ref):
    FIGURAS.mkdir(exist_ok=True)

    # Fig 1. Tasa nominal, inflación y tasa real
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(serie.index, serie["tasa_corto_plazo"], color=FRAMBUESA, label="Tasa nominal de corto plazo")
    ax.plot(serie.index, serie["inflacion_anual"], color=GRIS, lw=1.6, label="Inflación anual")
    ax.fill_between(serie.index, serie["tasa_real"], 0, color=PALO_ROSA, alpha=0.45, label="Tasa real (Fisher)")
    ax.axhline(0, color=CIRUELA, lw=0.8)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(pct))
    ax.set_title("Tasa nominal, inflación y tasa real ex post")
    ax.legend(loc="upper left")
    fig.savefig(FIGURAS / "fig01_tasas_inflacion.png")
    plt.close(fig)

    # Fig 2. Diagnóstico de la estimación
    r = serie["tasa_corto_plazo"].to_numpy()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4))
    ax1.scatter(r[:-1], r[1:], s=14, color=ROSA, alpha=0.7, edgecolor="none")
    xs = np.linspace(r.min(), r.max(), 50)
    ax1.plot(xs, est["alpha"] + est["beta"] * xs, color=VINO,
             label=f"$r_{{t+1}}$ = {est['alpha']:.4f} + {est['beta']:.4f} $r_t$")
    ax1.set_title("Regresión AR(1) de la tasa")
    ax1.set_xlabel("$r_t$")
    ax1.set_ylabel("$r_{t+1}$")
    ax1.xaxis.set_major_formatter(plt.FuncFormatter(pct))
    ax1.yaxis.set_major_formatter(plt.FuncFormatter(pct))
    ax1.legend()
    res = est["resid"] * 1e4
    ax2.hist(res, bins=25, density=True, color=PALO_ROSA, edgecolor="white")
    g = np.linspace(res.min(), res.max(), 200)
    ax2.plot(g, stats.norm.pdf(g, 0, res.std()), color=VINO)
    ax2.set_title("Residuales (puntos base) vs. normal")
    ax2.set_xlabel("Residual (pb)")
    fig.tight_layout()
    fig.savefig(FIGURAS / "fig02_diagnostico_estimacion.png")
    plt.close(fig)

    # Fig 3. Abanico de pronóstico
    fig, ax = plt.subplots(figsize=(10, 5))
    hist = serie["tasa_corto_plazo"].iloc[-60:]
    ax.plot(hist.index, hist, color=CIRUELA, label="Histórico")
    bandas = [(5, 95, PALO_ROSA, 0.45, "Intervalo 90%"), (25, 75, CHICLE, 0.45, "Intervalo 50%")]
    for lo, hi, col, alfa, lab in bandas:
        ax.fill_between(fechas_fut, np.percentile(fan, lo, axis=0), np.percentile(fan, hi, axis=0),
                        color=col, alpha=alfa, label=lab, lw=0)
    ax.plot(fechas_fut, fan.mean(axis=0), color=FRAMBUESA, label="Media simulada")
    for k in range(4):
        ax.plot(fechas_fut, fan[k], color=VINO, lw=0.7, alpha=0.6)
    ax.axhline(est["b"], color=GRIS, ls="--", lw=1.2)
    ax.text(hist.index[0], est["b"], f"Media de largo plazo b = {est['b']:.2%}", va="bottom",
            color=CIRUELA, fontsize=9)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(pct))
    ax.set_title("Pronóstico Monte Carlo de la tasa a 5 años")
    ax.legend(loc="lower left", ncol=2)
    fig.savefig(FIGURAS / "fig03_pronostico_abanico.png")
    plt.close(fig)

    # Fig 4. Curvas de rendimiento
    fig, ax = plt.subplots()
    for (etiqueta, tau, y), col in zip(curvas, [ROSA, FRAMBUESA, VINO]):
        ax.plot(tau, y, color=col, label=etiqueta)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(pct))
    ax.set_title("Curva de rendimiento cupón cero implícita en Vasicek")
    ax.set_xlabel("Plazo (años)")
    ax.set_ylabel("Rendimiento continuo")
    ax.legend()
    fig.savefig(FIGURAS / "fig04_curvas_rendimiento.png")
    plt.close(fig)

    # Fig 5. Validación Monte Carlo
    fig, ax = plt.subplots()
    ax.plot(mc_tabla["plazo"], mc_tabla["precio_analitico"], color=FRAMBUESA, marker="o", label="Fórmula cerrada")
    ax.errorbar(mc_tabla["plazo"], mc_tabla["precio_mc"], yerr=1.96 * mc_tabla["error_estandar"],
                fmt="D", color=VINO, ms=5, capsize=4, label="Monte Carlo (IC 95%)")
    ax.set_title("Precio de bono cupón cero: fórmula cerrada vs. Monte Carlo")
    ax.set_xlabel("Plazo (años)")
    ax.set_ylabel("Precio por $1 de nominal")
    ax.legend()
    fig.savefig(FIGURAS / "fig05_validacion_montecarlo.png")
    plt.close(fig)

    # Fig 6. Precio-rendimiento, duración y convexidad
    choques, exacto, dur, dur_conv = sens
    fig, ax = plt.subplots()
    ax.plot(choques * 1e4, exacto, color=FRAMBUESA, lw=2.6, label="Precio exacto")
    ax.plot(choques * 1e4, dur, color=GRIS, ls="--", label="Aproximación por duración")
    ax.plot(choques * 1e4, dur_conv, color=VINO, ls=":", lw=2.2, label="Duración + convexidad")
    ax.set_title(f"Sensibilidad del precio del bono {bono_ref} a cambios en tasa")
    ax.set_xlabel("Cambio en el rendimiento (puntos base)")
    ax.set_ylabel("Precio")
    ax.legend()
    fig.savefig(FIGURAS / "fig06_duracion_convexidad.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 6. Programa principal
# ---------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(description="Modelo de Vasicek y valuación de bonos")
    parser.add_argument("--lambda_riesgo", type=float, default=0.0, help="Precio de mercado del riesgo")
    parser.add_argument("--n_sim", type=int, default=10_000, help="Número de simulaciones Monte Carlo")
    args = parser.parse_args()
    lam = args.lambda_riesgo

    aplicar_estilo()
    RESULTADOS.mkdir(exist_ok=True)

    tasa = pd.read_csv(DATOS / "tasa_corto_plazo.csv", parse_dates=["fecha"])
    infl = pd.read_csv(DATOS / "inflacion_anual.csv", parse_dates=["fecha"])
    bonos = pd.read_csv(DATOS / "bonos.csv")
    verdad = pd.read_csv(DATOS / "parametros_verdaderos.csv").set_index("parametro")["valor"]

    serie = tasa.merge(infl, on="fecha").set_index("fecha")
    serie["tasa_real"] = (1 + serie["tasa_corto_plazo"]) / (1 + serie["inflacion_anual"]) - 1
    serie.round(6).to_csv(RESULTADOS / "serie_tasa_real.csv")

    # 1. Estimación
    r = serie["tasa_corto_plazo"].to_numpy()
    est = estimar_vasicek(r)
    a, b, sigma = est["a"], est["b"], est["sigma"]
    r0 = r[-1]
    tabla_est = pd.DataFrame({
        "estimado": [a, b, sigma, est["vida_media_anios"]],
        "verdadero": [verdad["a"], verdad["b"], verdad["sigma"], np.log(2) / verdad["a"]],
    }, index=["a (reversión)", "b (media largo plazo)", "sigma", "vida media (años)"])
    tabla_est.round(6).to_csv(RESULTADOS / "parametros_estimados.csv")

    # 2. Pronóstico
    anios = 5
    fan = simular(r0, a, b, sigma, anios, args.n_sim)[:, 1:]
    fechas_fut = pd.date_range(serie.index[-1] + pd.offsets.MonthEnd(1), periods=anios * 12, freq="ME")
    hor = np.array([1, 2, 3, 5])
    m, s = momentos(r0, a, b, sigma, hor)
    pron = pd.DataFrame({"horizonte_anios": hor, "media_analitica": m, "desv_analitica": s,
                         "media_mc": fan[:, hor * 12 - 1].mean(axis=0),
                         "desv_mc": fan[:, hor * 12 - 1].std(axis=0),
                         "p5": np.percentile(fan[:, hor * 12 - 1], 5, axis=0),
                         "p95": np.percentile(fan[:, hor * 12 - 1], 95, axis=0)})
    pron.round(6).to_csv(RESULTADOS / "pronostico.csv", index=False)

    # 3. Curvas y validación Monte Carlo
    tau = np.linspace(0.25, 30, 120)
    curvas = [(f"Tasa corta baja ({0.04:.0%})", tau, rendimiento_cupon_cero(0.04, tau, a, b, sigma, lam)),
              (f"Tasa corta actual ({r0:.2%})", tau, rendimiento_cupon_cero(r0, tau, a, b, sigma, lam)),
              (f"Tasa corta alta ({0.11:.0%})", tau, rendimiento_cupon_cero(0.11, tau, a, b, sigma, lam))]
    pd.DataFrame({"plazo": tau, "baja": curvas[0][2], "actual": curvas[1][2], "alta": curvas[2][2]}
                 ).round(6).to_csv(RESULTADOS / "curvas_rendimiento.csv", index=False)
    filas = []
    for T in [1, 2, 5, 10]:
        p_mc, ee = precio_mc_cupon_cero(r0, T, a, b, sigma, args.n_sim, lam)
        p_an = float(precio_cupon_cero(r0, T, a, b, sigma, lam))
        filas.append({"plazo": T, "precio_analitico": p_an, "precio_mc": p_mc,
                      "error_estandar": ee, "dif_relativa_%": (p_mc / p_an - 1) * 100})
    mc_tabla = pd.DataFrame(filas)
    mc_tabla.round(6).to_csv(RESULTADOS / "validacion_montecarlo.csv", index=False)

    # 4. Bonos con cupón
    tabla_bonos = pd.DataFrame([analizar_bono(f, r0, a, b, sigma, lam) for f in bonos.itertuples()])
    tabla_bonos.round(4).to_csv(RESULTADOS / "valuacion_bonos.csv", index=False)

    # 5. Sensibilidad (bono de 10 años)
    fila10 = next(bonos[bonos["plazo_anios"] == 10].itertuples())
    ref = tabla_bonos[tabla_bonos["plazo"] == 10].iloc[0]
    sens = sensibilidad(fila10, ref["ytm_%"] / 100, ref["precio"])
    idx = [np.argmin(np.abs(sens[0] - d)) for d in (-0.02, -0.01, 0.01, 0.02)]
    tabla_sens = pd.DataFrame({"choque_pb": (sens[0][idx] * 1e4).round().astype(int),
                               "precio_exacto": sens[1][idx], "aprox_duracion": sens[2][idx],
                               "aprox_dur_convexidad": sens[3][idx]})
    tabla_sens.round(4).to_csv(RESULTADOS / "sensibilidad_bono10.csv", index=False)

    graficar(serie, est, fan, fechas_fut, curvas, mc_tabla, sens, fila10.bono)

    pd.options.display.float_format = "{:,.5f}".format
    print("\n=== Modelo de Vasicek y valuación de bonos ===\n")
    print(f"Observaciones: {len(r)} meses | R² AR(1): {est['r2']:.4f} | tasa actual r0 = {r0:.4%}\n")
    print("Parámetros estimados vs. verdaderos:\n", tabla_est.to_string(), "\n")
    print("Pronóstico:\n", pron.to_string(index=False), "\n")
    print("Validación Monte Carlo:\n", mc_tabla.to_string(index=False), "\n")
    print("Valuación de bonos:\n", tabla_bonos.to_string(index=False), "\n")
    print("Sensibilidad bono 10A:\n", tabla_sens.to_string(index=False))
    print("\nArchivos generados en resultados/ y figures/")


if __name__ == "__main__":
    matplotlib.use("Agg")  # backend sin ventana: funciona en cualquier equipo/servidor
    main()
