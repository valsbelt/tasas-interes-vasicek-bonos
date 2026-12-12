"""
descargar_banxico.py  (OPCIONAL)
--------------------------------
Descarga series REALES del Sistema de Información Económica (SIE) de
Banco de México y las guarda con el formato que usa el proyecto:

    SF43783  TIIE a 28 días (% anual)     -> data/tasa_corto_plazo.csv
    SP1      INPC (índice)                -> data/inflacion_anual.csv
                                             (variación anual a 12 meses)

Pasos:
    1. Obtenga un token gratuito en
       https://www.banxico.org.mx/SieAPIRest/service/v1/token
    2. Guárdelo como variable de entorno:
         Windows (PowerShell):  $env:BANXICO_TOKEN="su_token"
         macOS / Linux:         export BANXICO_TOKEN="su_token"
    3. Ejecute:  python src/descargar_banxico.py
    4. Ejecute:  python src/modelo_tasas.py

Verifique las claves de serie en el catálogo del SIE si Banxico las
actualiza. El archivo data/parametros_verdaderos.csv solo tiene sentido
con los datos simulados; con datos reales la columna "verdadero" se
conserva únicamente como referencia.
"""
import json
import os
import urllib.request
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
URL = "https://www.banxico.org.mx/SieAPIRest/service/v1/series/{serie}/datos/{ini}/{fin}"


def descargar(serie: str, token: str, ini="2007-01-01", fin="2024-12-31") -> pd.Series:
    req = urllib.request.Request(URL.format(serie=serie, ini=ini, fin=fin),
                                 headers={"Bmx-Token": token, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        datos = json.load(r)["bmx"]["series"][0]["datos"]
    s = pd.Series({pd.to_datetime(d["fecha"], dayfirst=True): float(d["dato"].replace(",", ""))
                   for d in datos if d["dato"] not in ("N/E", "")})
    return s.sort_index()


def main() -> None:
    token = os.environ.get("BANXICO_TOKEN")
    if not token:
        raise SystemExit("Defina la variable de entorno BANXICO_TOKEN (ver instrucciones arriba).")

    tiie = descargar("SF43783", token).resample("ME").mean() / 100
    inpc = descargar("SP1", token).resample("ME").last()
    infl = inpc.pct_change(12)

    df = pd.DataFrame({"tasa_corto_plazo": tiie, "inflacion_anual": infl}).dropna()
    df = df.loc["2008-01-01":]
    df.index.name = "fecha"
    df[["tasa_corto_plazo"]].round(6).to_csv(RAIZ / "data" / "tasa_corto_plazo.csv")
    df[["inflacion_anual"]].round(6).to_csv(RAIZ / "data" / "inflacion_anual.csv")
    print(f"{len(df)} meses guardados en data/ (TIIE 28 e inflación anual)")


if __name__ == "__main__":
    main()
