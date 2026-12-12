<p align="center">
  <img src="assets/banner.svg" alt="Tasas de interés y bonos" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-B83280?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Modelos-Estocásticos-EC4899?style=for-the-badge" alt="Modelos">
  <img src="https://img.shields.io/badge/Área-Renta%20fija%20%7C%20Economía-8E2A5E?style=for-the-badge" alt="Área">
  <img src="https://img.shields.io/badge/Licencia-MIT-F472B6?style=for-the-badge" alt="Licencia">
</p>

<p align="center">
  <a href="#-resumen-ejecutivo">Resumen</a> ·
  <a href="#-resultados-principales">Resultados</a> ·
  <a href="#%EF%B8%8F-requisitos-del-entorno">Requisitos</a> ·
  <a href="#-guía-de-ejecución-paso-a-paso">Ejecución</a> ·
  <a href="#-datos">Datos</a> ·
  <a href="docs/documento_teorico.pdf">Documento teórico (PDF)</a>
</p>

---

## 🌸 Resumen ejecutivo

Modelación estocástica de la **tasa de interés de corto plazo** con el **modelo de Vasicek** y su aplicación a la **valuación de bonos**. El proyecto:

1. Estima los parámetros $(a, b, \sigma)$ por **máxima verosimilitud** y valida el estimador contra los parámetros verdaderos.
2. **Pronostica** la tasa a cinco años con **simulación Monte Carlo** (abanico de escenarios).
3. Obtiene la **curva cupón cero** con la fórmula cerrada de Vasicek y la valida con Monte Carlo.
4. Valúa cinco bonos de tasa fija (estilo Bonos M) y calcula **YTM, duración, convexidad y DV01**.
5. Mide la **tasa real** con la **ecuación de Fisher**.

> [!NOTE]
> **Problema de negocio:** la tasa de interés determina el valor de bonos, créditos, reservas actuariales y pensiones. Medir su comportamiento y su efecto en precios es la base de la gestión de activos y pasivos (ALM) de aseguradoras y afores y del trabajo de las mesas de renta fija.

## 💭 Por qué hice este proyecto

La tasa de interés y la inflación son las variables financieras que más se sienten en la vida diaria: determinan cuánto cuesta un crédito, cuánto rinde el ahorro y cuánto alcanza el salario. En los últimos años, la inflación elevada en México afectó con más fuerza a los hogares de menores ingresos. Con este proyecto quise entender **cómo se modelan las tasas, cómo afectan el valor de los bonos y qué significa realmente una tasa real negativa** para quien ahorra.

## 📊 Resultados principales

| Parámetro | Estimado | Verdadero | Error |
|---|---:|---:|---:|
| $a$ (velocidad de reversión) | 0.412 | 0.400 | 3.0 % |
| $b$ (media de largo plazo) | 6.90 % | 6.80 % | 1.4 % |
| $\sigma$ (volatilidad) | 1.16 % | 1.20 % | 3.1 % |

| Bono | Precio | YTM | Duración mod. | Convexidad |
|---|---:|---:|---:|---:|
| M 3A | 101.75 | 6.35 % | 2.68 | 8.8 |
| M 10A | 107.80 | 6.67 % | 7.02 | 63.2 |
| M 30A | 118.48 | 6.80 % | 12.34 | 245.2 |

- ✅ La fórmula cerrada y Monte Carlo coinciden con diferencias **menores a 0.07 %**.
- 📉 Ante +200 pb, la aproximación por duración falla por \$1.28 por cada \$100; con **convexidad** el error baja a **\$0.09**.
- 💸 La tasa real fue **negativa en 26 de 204 meses**.

<table>
  <tr>
    <td width="50%"><img src="figures/fig03_pronostico_abanico.png" alt="Pronóstico"></td>
    <td width="50%"><img src="figures/fig04_curvas_rendimiento.png" alt="Curvas"></td>
  </tr>
  <tr>
    <td align="center"><sub>Abanico de pronóstico Monte Carlo</sub></td>
    <td align="center"><sub>Curvas cupón cero implícitas</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="figures/fig06_duracion_convexidad.png" alt="Duración y convexidad"></td>
    <td width="50%"><img src="figures/fig01_tasas_inflacion.png" alt="Tasa real"></td>
  </tr>
  <tr>
    <td align="center"><sub>Duración y convexidad (bono 10A)</sub></td>
    <td align="center"><sub>Tasa nominal, inflación y tasa real</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="figures/fig02_diagnostico_estimacion.png" alt="Diagnóstico"></td>
    <td width="50%"><img src="figures/fig05_validacion_montecarlo.png" alt="Validación"></td>
  </tr>
  <tr>
    <td align="center"><sub>Diagnóstico de la estimación</sub></td>
    <td align="center"><sub>Validación Monte Carlo</sub></td>
  </tr>
</table>

## 📁 Estructura del repositorio

```
tasas-interes-vasicek-bonos/
├── README.md
├── requirements.txt
├── LICENSE
├── assets/banner.svg
├── data/
│   ├── tasa_corto_plazo.csv        tasa mensual 2008-2024
│   ├── inflacion_anual.csv         inflación anual mensual 2008-2024
│   ├── bonos.csv                   características de 5 bonos
│   └── parametros_verdaderos.csv   parámetros usados en la simulación
├── docs/
│   ├── documento_teorico.pdf       documento teórico y metodológico
│   └── documento_teorico.md
├── src/
│   ├── generar_datos.py            genera los CSV de data/
│   ├── modelo_tasas.py             script principal
│   ├── descargar_banxico.py        (opcional) datos reales del SIE de Banxico
│   └── estilo.py                   paleta y estilo de las gráficas
├── notebooks/
│   └── analisis_tasas.ipynb        recorrido interactivo con resultados
├── figures/                        gráficas generadas (PNG)
└── resultados/                     tablas generadas (CSV)
```

## ⚙️ Requisitos del entorno

| Software | Versión mínima | Probado con |
|---|---|---|
| Python | 3.10 | 3.13 |
| numpy | 1.24 | 2.5 |
| pandas | 2.2 | 3.0 |
| scipy | 1.10 | 1.18 |
| matplotlib | 3.7 | 3.11 |
| jupyter *(opcional)* | 1.0 | — |

## 🚀 Guía de ejecución paso a paso

**1. Clonar el repositorio**

```bash
git clone https://github.com/valsbelt/tasas-interes-vasicek-bonos.git
cd tasas-interes-vasicek-bonos
```

**2. Crear y activar un entorno virtual**

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS / Linux
```

**3. Instalar dependencias**

```bash
pip install -r requirements.txt
```

**4. (Opcional) Regenerar los datos simulados** — ya vienen en `data/`; la semilla fija los reproduce idénticos.

```bash
python src/generar_datos.py
```

**5. Ejecutar el modelo** (≈ 2 segundos)

```bash
python src/modelo_tasas.py
# parámetros opcionales:
python src/modelo_tasas.py --lambda_riesgo 0.1 --n_sim 20000
```

| Parámetro | Significado | Valor por omisión |
|---|---|---|
| `--lambda_riesgo` | precio de mercado del riesgo $\lambda$ | 0.0 |
| `--n_sim` | número de trayectorias Monte Carlo | 10,000 |

**6. Revisar las salidas**

| Archivo | Contenido |
|---|---|
| `resultados/parametros_estimados.csv` | $a, b, \sigma$ y vida media: estimados vs. verdaderos |
| `resultados/pronostico.csv` | media, desviación y percentiles a 1, 2, 3 y 5 años |
| `resultados/curvas_rendimiento.csv` | curvas cupón cero (3 escenarios) |
| `resultados/validacion_montecarlo.csv` | fórmula cerrada vs. Monte Carlo |
| `resultados/valuacion_bonos.csv` | precio, YTM, duraciones, convexidad, DV01 |
| `resultados/sensibilidad_bono10.csv` | choques de ±100 y ±200 pb |
| `resultados/serie_tasa_real.csv` | tasa nominal, inflación y tasa real |
| `figures/fig01` … `fig06` | gráficas del análisis |

**7. (Opcional) Cuaderno interactivo**

```bash
jupyter notebook notebooks/analisis_tasas.ipynb
```

## 🗂 Datos

| Archivo | Columnas | Descripción |
|---|---|---|
| `tasa_corto_plazo.csv` | `fecha`, `tasa_corto_plazo` | tasa anual en decimales, fin de mes, ene 2008 – dic 2024 (204 obs.) |
| `inflacion_anual.csv` | `fecha`, `inflacion_anual` | inflación anual en decimales, mismo periodo |
| `bonos.csv` | `bono`, `plazo_anios`, `tasa_cupon_anual`, `frecuencia_cupon`, `valor_nominal` | cinco bonos de tasa fija con cupón semestral |
| `parametros_verdaderos.csv` | `parametro`, `valor` | $a=0.40$, $b=0.068$, $\sigma=0.012$ usados en la simulación |

La tasa se **simula con la solución exacta del modelo de Vasicek** con parámetros conocidos. Esto permite comprobar que el estimador funciona (con datos reales los parámetros verdaderos son desconocidos).

> [!TIP]
> **Usar datos reales de Banco de México (TIIE 28 días e INPC):**
> 1. Obtenga un token gratuito en el [SIE-API de Banxico](https://www.banxico.org.mx/SieAPIRest/service/v1/).
> 2. `export BANXICO_TOKEN="su_token"` (en Windows: `$env:BANXICO_TOKEN="su_token"`).
> 3. `python src/descargar_banxico.py` y después `python src/modelo_tasas.py`.

## 📐 Metodología (resumen)

| Concepto | Fórmula |
|---|---|
| Modelo | $dr_t = a(b - r_t)\,dt + \sigma\,dW_t$ |
| Discretización exacta | $r_{t+\Delta} = \alpha + \beta r_t + \varepsilon_t$, $\beta = e^{-a\Delta}$ |
| Estimadores | $\hat a = -\ln\hat\beta/\Delta$, $\hat b = \hat\alpha/(1-\hat\beta)$ |
| Cupón cero | $P(t,T) = A(\tau)e^{-B(\tau)r_t}$, $B(\tau) = (1-e^{-a\tau})/a$ |
| Sensibilidad | $\Delta P/P \approx -D_{mod}\Delta y + \tfrac12 C(\Delta y)^2$ |
| Fisher | $1 + i = (1 + r^{real})(1 + \pi)$ |

📄 Justificación, derivaciones y discusión de resultados: **[documento teórico (PDF)](docs/documento_teorico.pdf)**.

## 👩‍💼 Autoría

**Valeria Giovanna Beltrán González** · Actuaría, UMSNH · [valegbgleo@gmail.com](mailto:valegbgleo@gmail.com) · [LinkedIn](https://www.linkedin.com/in/valeria-giovanna-beltr%C3%A1n-gonz%C3%A1lez-80aa4a455) · [Portafolio](https://github.com/valsbelt)

Proyecto de autoría propia desarrollado para la materia de Cálculo Actuarial. Distribuido bajo licencia [MIT](LICENSE).
