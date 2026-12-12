"""
generar_datos.py
----------------
Genera los insumos del proyecto de forma reproducible:

1. data/tasa_corto_plazo.csv
   Serie mensual (2008-2024) de una tasa de interés de corto plazo
   (análoga a la TIIE a 28 días / Cetes 28) simulada con la solución
   EXACTA del modelo de Vasicek:
       r(t+dt) = r(t) e^{-a dt} + b (1 - e^{-a dt}) + sigma * sqrt((1 - e^{-2 a dt}) / (2a)) * Z
   Los parámetros "verdaderos" se guardan para validar el estimador.

2. data/inflacion_anual.csv
   Inflación anual mensualizada (análoga al INPC) simulada como un
   proceso AR(1) alrededor de la meta de 3 % +/- 1 pp.

3. data/bonos.csv
   Características de cinco bonos gubernamentales a tasa fija con cupón
   semestral (estilo Bonos M), valor nominal 100.

Para descargar datos REALES de Banxico (SIE API), vea el README.

Uso:
    python src/generar_datos.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "data"
SEMILLA = 1977  # año de publicación del modelo de Vasicek

# Parámetros verdaderos del proceso (anualizados)
A_VERDADERA = 0.40      # velocidad de reversión a la media
B_VERDADERA = 0.068     # nivel de largo plazo (6.8 %)
SIGMA_VERDADERA = 0.012 # volatilidad instantánea
R0 = 0.075
DT = 1 / 12


def simular_tasa(rng: np.random.Generator, fechas: pd.DatetimeIndex) -> np.ndarray:
    a, b, s = A_VERDADERA, B_VERDADERA, SIGMA_VERDADERA
    e = np.exp(-a * DT)
    desv = s * np.sqrt((1 - e**2) / (2 * a))
    r = np.empty(len(fechas))
    r[0] = R0
    for t in range(1, len(fechas)):
        r[t] = r[t - 1] * e + b * (1 - e) + desv * rng.standard_normal()
    return r


def simular_inflacion(rng: np.random.Generator, n: int) -> np.ndarray:
    phi, media, s = 0.93, 0.042, 0.0045
    pi = np.empty(n)
    pi[0] = 0.040
    for t in range(1, n):
        pi[t] = media + phi * (pi[t - 1] - media) + s * rng.standard_normal()
    # Choque inflacionario post-pandemia (2021-2023)
    idx = np.arange(n)
    pico = 176  # índice de sep-2022 (pico inflacionario)
    pi += 0.035 * np.exp(-0.5 * ((idx - pico) / 7) ** 2)
    return np.clip(pi, 0.02, None)


def main() -> None:
    DATOS.mkdir(exist_ok=True)
    rng = np.random.default_rng(SEMILLA)
    fechas = pd.date_range("2008-01-31", "2024-12-31", freq="ME")

    tasa = pd.DataFrame({"fecha": fechas.date, "tasa_corto_plazo": simular_tasa(rng, fechas).round(6)})
    tasa.to_csv(DATOS / "tasa_corto_plazo.csv", index=False)

    infl = pd.DataFrame({"fecha": fechas.date,
                         "inflacion_anual": simular_inflacion(rng, len(fechas)).round(6)})
    infl.to_csv(DATOS / "inflacion_anual.csv", index=False)

    bonos = pd.DataFrame({
        "bono": ["M 3A", "M 5A", "M 10A", "M 20A", "M 30A"],
        "plazo_anios": [3, 5, 10, 20, 30],
        "tasa_cupon_anual": [0.0700, 0.0750, 0.0775, 0.0800, 0.0825],
        "frecuencia_cupon": [2, 2, 2, 2, 2],
        "valor_nominal": [100, 100, 100, 100, 100],
    })
    bonos.to_csv(DATOS / "bonos.csv", index=False)

    pd.DataFrame({"parametro": ["a", "b", "sigma", "r0", "dt"],
                  "valor": [A_VERDADERA, B_VERDADERA, SIGMA_VERDADERA, R0, DT]}
                 ).to_csv(DATOS / "parametros_verdaderos.csv", index=False)
    print(f"Tasa: {len(tasa)} meses | Inflación: {len(infl)} meses | Bonos: {len(bonos)}")


if __name__ == "__main__":
    main()
