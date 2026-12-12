---
title: "Modelación estocástica de tasas de interés y valuación de bonos"
subtitle: "Modelo de Vasicek, curva cupón cero, duración, convexidad y tasa real"
author: 'Valeria Giovanna Beltrán González`\\[4pt]`{=latex}Licenciatura en Actuaría · Universidad Michoacana de San Nicolás de Hidalgo`\\`{=latex}[valegbgleo@gmail.com](mailto:valegbgleo@gmail.com)`\\[4pt]`{=latex}GitHub: [github.com/valsbelt](https://github.com/valsbelt) · LinkedIn: [Valeria Beltrán](https://www.linkedin.com/in/valeria-giovanna-beltr%C3%A1n-gonz%C3%A1lez-80aa4a455)`\\`{=latex}Repositorio del proyecto: [github.com/valsbelt/tasas-interes-vasicek-bonos](https://github.com/valsbelt/tasas-interes-vasicek-bonos)'
date: "Diciembre 2026"
lang: es
toc: true
numbersections: true
---

# Porqué: problemática y contexto

La tasa de interés es la variable más importante para valuar cualquier flujo futuro. Determina el precio de los bonos, el costo del crédito, el rendimiento de las reservas de una aseguradora o de un fondo de pensiones y la tasa técnica con la que se calculan primas y pasivos actuariales. En México, la política monetaria de Banco de México ha movido la tasa objetivo de alrededor de 3 % a 11.25 % en poco más de una década, lo que muestra que suponer una tasa constante puede producir errores de valuación importantes.

Dos hechos empíricos guían la modelación:

1. **Reversión a la media.** Las tasas no crecen ni caen indefinidamente: cuando están muy altas tienden a bajar y viceversa, porque la política monetaria y la actividad económica las acotan.
2. **Incertidumbre.** La trayectoria futura es aleatoria, por lo que el precio de un bono depende de la distribución completa de tasas futuras y no solo de su valor esperado.

El modelo de **Vasicek (1977)** incorpora ambos hechos en una ecuación diferencial estocástica sencilla que admite fórmulas cerradas para el precio de los bonos. Por eso es la base didáctica y práctica de la modelación de tasas en finanzas y en ciencia actuarial.

Además, para un inversionista lo relevante es el poder adquisitivo: una tasa nominal de 8 % con inflación de 9 % implica una **tasa real negativa**. La ecuación de Fisher conecta ambos mundos.

Desde una perspectiva social, las tasas de interés y la inflación son las variables financieras que más directamente afectan a los hogares mexicanos: determinan el costo del crédito, el rendimiento del ahorro y el poder adquisitivo del salario. Los episodios de inflación alta afectan con mayor fuerza a las familias de menores ingresos, que destinan una mayor parte de su gasto a bienes básicos. Esta es la motivación personal de la autora, estudiante de Actuaría en la Universidad Michoacana de San Nicolás de Hidalgo, con enfoque en bases de datos y finanzas.

# Para qué: objetivos e impacto

**Objetivo general.** Estimar un modelo estocástico de tasas de interés a partir de datos históricos y utilizarlo para construir la curva de rendimiento, valuar bonos y medir su sensibilidad a movimientos de tasas.

**Objetivos específicos.**

- Estimar los parámetros $(a, b, \sigma)$ del modelo de Vasicek por máxima verosimilitud y validar el estimador contra los parámetros verdaderos.
- Pronosticar la tasa a cinco años con simulación Monte Carlo y con los momentos analíticos del modelo.
- Obtener la curva cupón cero implícita y validar la fórmula cerrada con Monte Carlo.
- Valuar cinco bonos gubernamentales con cupón y calcular rendimiento al vencimiento, duración, convexidad y DV01.
- Cuantificar la tasa real ex post mediante la ecuación de Fisher.

**Impacto profesional.** Estas herramientas son las que usan las mesas de renta fija, las áreas de gestión de activos y pasivos (ALM) de aseguradoras y afores, y los actuarios que fijan tasas técnicas o calculan el requerimiento de capital por riesgo de tasa.

# Cómo: marco teórico

## El modelo de Vasicek

La tasa de corto plazo $r_t$ sigue un proceso de Ornstein-Uhlenbeck:

$$dr_t = a\,(b - r_t)\,dt + \sigma\,dW_t,$$

donde $a > 0$ es la **velocidad de reversión**, $b$ el **nivel de largo plazo**, $\sigma$ la **volatilidad** y $W_t$ un movimiento browniano. Cuando $r_t > b$ el término de deriva es negativo y empuja la tasa hacia abajo; cuando $r_t < b$, hacia arriba. La **vida media** $\ln 2 / a$ indica cuánto tarda en cerrarse la mitad de la brecha con $b$.

## Solución exacta y distribución

Aplicando el lema de Itô a $e^{at}r_t$ se obtiene

$$r_{t+\Delta} = r_t\,e^{-a\Delta} + b\,(1 - e^{-a\Delta}) + \sigma\int_t^{t+\Delta} e^{-a(t+\Delta-s)}\,dW_s.$$

Por lo tanto, dado $r_t$, la tasa futura es normal con

$$\mathbb{E}[r_{t+\Delta}\mid r_t] = b + (r_t - b)e^{-a\Delta}, \qquad \operatorname{Var}[r_{t+\Delta}\mid r_t] = \frac{\sigma^2}{2a}\left(1 - e^{-2a\Delta}\right).$$

Cuando $\Delta\to\infty$, la distribución converge a $N\!\left(b,\ \sigma^2/2a\right)$. Una limitación conocida es que la normalidad permite tasas negativas con probabilidad positiva, aunque pequeña para parámetros realistas.

## Estimación por máxima verosimilitud

La solución exacta es un proceso autorregresivo de orden 1:

$$r_{t+\Delta} = \alpha + \beta\,r_t + \varepsilon_t, \qquad \varepsilon_t \sim N(0, s_\varepsilon^2),$$

con $\beta = e^{-a\Delta}$, $\alpha = b(1-\beta)$ y $s_\varepsilon^2 = \sigma^2(1 - \beta^2)/2a$. Como los errores son normales e independientes, maximizar la verosimilitud condicional equivale a mínimos cuadrados ordinarios. Los parámetros se recuperan con

$$\hat a = -\frac{\ln\hat\beta}{\Delta}, \qquad \hat b = \frac{\hat\alpha}{1-\hat\beta}, \qquad \hat\sigma = s_\varepsilon\sqrt{\frac{2\hat a}{1-\hat\beta^2}}.$$

## Precio de un bono cupón cero

Bajo la medida neutral al riesgo $\mathbb{Q}$, el precio en $t$ de un bono que paga \$1 en $T$ es

$$P(t,T) = \mathbb{E}^{\mathbb{Q}}\!\left[\exp\!\left(-\int_t^T r_s\,ds\right)\Big|\;r_t\right].$$

En el modelo de Vasicek esta esperanza tiene forma cerrada. Con $\tau = T-t$:

$$P(t,T) = A(\tau)\,e^{-B(\tau)\,r_t}, \qquad B(\tau) = \frac{1-e^{-a\tau}}{a},$$

$$\ln A(\tau) = \left(b^{*} - \frac{\sigma^2}{2a^2}\right)\left(B(\tau) - \tau\right) - \frac{\sigma^2 B(\tau)^2}{4a},$$

donde $b^{*} = b - \lambda\sigma/a$ incorpora el precio de mercado del riesgo $\lambda$ (en el caso base $\lambda = 0$). El rendimiento continuo del cupón cero es $y(\tau) = -\ln P(t,T)/\tau$. Como $\ln P$ es afín en $r_t$, Vasicek pertenece a la familia de **modelos afines** de estructura temporal.

**Forma de la curva.** Cuando $\tau\to\infty$, $y(\tau) \to y_\infty = b^{*} - \sigma^2/(2a^2)$. Si $r_t$ está por debajo de ese nivel la curva es creciente; si está muy por arriba es invertida; en una zona intermedia puede presentar una joroba.

## Bonos con cupón y medidas de sensibilidad

Un bono con valor nominal $F$, tasa cupón $c$ y $f$ pagos al año tiene flujos $CF_k = Fc/f$ en $t_k = k/f$ y $F$ adicional al vencimiento. Su precio en el modelo es

$$\text{Precio} = \sum_k CF_k\,P(0, t_k).$$

El **rendimiento al vencimiento** $y$ es la tasa única que iguala $\text{Precio} = \sum_k CF_k(1+y/f)^{-f t_k}$. A partir de ella:

$$D_{Mac} = \frac{1}{\text{Precio}}\sum_k t_k\,\frac{CF_k}{(1+y/f)^{f t_k}}, \qquad D_{mod} = \frac{D_{Mac}}{1+y/f},$$

$$\text{Convexidad} = \frac{1}{\text{Precio}\,(1+y/f)^2}\sum_k \frac{CF_k\,t_k\,(t_k + 1/f)}{(1+y/f)^{f t_k}}, \qquad \text{DV01} = \frac{D_{mod}\cdot\text{Precio}}{10{,}000}.$$

La expansión de Taylor de segundo orden aproxima el cambio de precio ante un choque $\Delta y$:

$$\frac{\Delta\text{Precio}}{\text{Precio}} \approx -D_{mod}\,\Delta y + \tfrac12\,\text{Convexidad}\,(\Delta y)^2.$$

## Ecuación de Fisher

La tasa real ex post $r^{real}$ satisface $(1 + i) = (1 + r^{real})(1+\pi)$, donde $i$ es la tasa nominal y $\pi$ la inflación observada:

$$r^{real} = \frac{1+i}{1+\pi} - 1 \approx i - \pi.$$

# Cómo: metodología paso a paso

1. **Datos** (`src/generar_datos.py`). Se genera una serie mensual de enero de 2008 a diciembre de 2024 (204 observaciones) con la transición exacta de Vasicek y parámetros conocidos $a = 0.40$, $b = 6.8\%$, $\sigma = 1.2\%$. Conocer los parámetros verdaderos permite **validar el estimador**, algo imposible con datos reales. También se genera la inflación anual como un AR(1) alrededor de 4.2 % con un choque post-pandemia, y una lista de cinco bonos de tasa fija con cupón semestral (estilo Bonos M de 3 a 30 años). El README explica cómo usar series reales de Banxico.
2. **Estimación** por MCO sobre la regresión AR(1) y recuperación de $(a, b, \sigma)$.
3. **Diagnóstico**: gráfica de dispersión $r_t$ vs $r_{t+1}$, $R^2$ y normalidad de los residuales.
4. **Pronóstico**: 10,000 trayectorias Monte Carlo a 5 años desde la última tasa observada; comparación con media y desviación analíticas.
5. **Curva cupón cero** para tres niveles de tasa corta (baja, actual y alta).
6. **Validación Monte Carlo** del precio cupón cero: se simulan trayectorias semanales, se integra la tasa con la regla del trapecio y se promedia el factor de descuento.
7. **Valuación de bonos**: precio con la curva de Vasicek, YTM con el método de Brent, duraciones, convexidad y DV01.
8. **Sensibilidad** del bono a 10 años ante choques paralelos de −300 a +300 pb: precio exacto contra aproximaciones de primer y segundo orden.
9. **Tasa real** mensual con la ecuación de Fisher.

# Resultados

## Datos y tasa real

![Tasa nominal de corto plazo, inflación anual y tasa real ex post.](../figures/fig01_tasas_inflacion.png){width=95%}

La tasa nominal osciló entre 3.7 % y 9.9 %. La tasa real promedio fue de 2.1 %, pero fue **negativa en 26 de 204 meses**, principalmente en los episodios en que la inflación subió más rápido que la tasa nominal.

## Estimación de parámetros

| Parámetro | Estimado | Verdadero | Error relativo |
|---|---:|---:|---:|
| $a$ (velocidad de reversión) | 0.4120 | 0.4000 | 3.0 % |
| $b$ (nivel de largo plazo) | 6.896 % | 6.800 % | 1.4 % |
| $\sigma$ (volatilidad) | 1.163 % | 1.200 % | 3.1 % |
| Vida media (años) | 1.68 | 1.73 | 2.9 % |

La regresión AR(1) tiene $R^2 = 0.929$ y $\hat\beta = 0.966$. El estimador recupera los tres parámetros con errores menores a 3.1 %, lo que valida la implementación.

![Regresión AR(1) y distribución de los residuales.](../figures/fig02_diagnostico_estimacion.png){width=100%}

## Pronóstico

| Horizonte | Media analítica | Media Monte Carlo | Desv. analítica | Desv. Monte Carlo | Percentil 5 | Percentil 95 |
|---:|---:|---:|---:|---:|---:|---:|
| 1 año | 6.18 % | 6.17 % | 0.96 % | 0.96 % | 4.59 % | 7.75 % |
| 2 años | 6.42 % | 6.41 % | 1.15 % | 1.14 % | 4.53 % | 8.28 % |
| 5 años | 6.76 % | 6.76 % | 1.27 % | 1.27 % | 4.69 % | 8.88 % |

![Abanico de pronóstico Monte Carlo a cinco años.](../figures/fig03_pronostico_abanico.png){width=95%}

Partiendo de una tasa actual de 5.81 %, el modelo pronostica un regreso gradual hacia el nivel de largo plazo de 6.9 %. La incertidumbre se estabiliza después de unos tres años, como predice la varianza estacionaria $\sigma^2/2a$.

## Curva de rendimiento

![Curvas cupón cero para distintos niveles de tasa corta.](../figures/fig04_curvas_rendimiento.png){width=88%}

Con la tasa actual (5.81 %), la curva es **creciente**; con una tasa corta de 11 % la curva se **invierte**. En todos los casos los rendimientos de largo plazo convergen al mismo nivel asintótico, cercano a 6.9 %.

## Validación Monte Carlo

| Plazo | Fórmula cerrada | Monte Carlo | Error estándar | Diferencia relativa |
|---:|---:|---:|---:|---:|
| 1 | 0.94174 | 0.94169 | 0.00005 | −0.005 % |
| 2 | 0.88426 | 0.88414 | 0.00013 | −0.014 % |
| 5 | 0.72543 | 0.72521 | 0.00028 | −0.030 % |
| 10 | 0.51629 | 0.51593 | 0.00037 | −0.070 % |

![Precio cupón cero: fórmula cerrada vs. Monte Carlo con intervalo de 95 %.](../figures/fig05_validacion_montecarlo.png){width=85%}

Las diferencias son inferiores a 0.07 % y quedan dentro del intervalo de confianza de 95 %, lo que confirma la fórmula cerrada.

## Valuación de bonos

| Bono | Cupón | Precio | YTM | $D_{Mac}$ | $D_{mod}$ | Convexidad | DV01 |
|---|---:|---:|---:|---:|---:|---:|---:|
| M 3A | 7.00 % | 101.752 | 6.35 % | 2.76 | 2.68 | 8.8 | 0.027 |
| M 5A | 7.50 % | 104.222 | 6.50 % | 4.28 | 4.14 | 20.9 | 0.043 |
| M 10A | 7.75 % | 107.801 | 6.67 % | 7.26 | 7.02 | 63.2 | 0.076 |
| M 20A | 8.00 % | 113.395 | 6.77 % | 10.87 | 10.51 | 161.2 | 0.119 |
| M 30A | 8.25 % | 118.485 | 6.80 % | 12.75 | 12.34 | 245.2 | 0.146 |

Todos los bonos cotizan sobre la par porque su cupón supera el rendimiento implícito en la curva. La duración y la convexidad crecen con el plazo: el bono a 30 años es casi cinco veces más sensible a la tasa que el de 3 años.

## Duración y convexidad

| Choque | Precio exacto | Solo duración | Duración + convexidad |
|---:|---:|---:|---:|
| −200 pb | 124.398 | 122.939 | 124.302 |
| −100 pb | 115.722 | 115.370 | 115.711 |
| +100 pb | 100.561 | 100.231 | 100.572 |
| +200 pb | 93.938 | 92.662 | 94.025 |

![Precio del bono a 10 años frente a cambios en el rendimiento.](../figures/fig06_duracion_convexidad.png){width=88%}

Ante un alza de 200 pb, la aproximación por duración se equivoca en 1.28 pesos por cada 100 de nominal; al agregar la convexidad el error baja a 0.09. La convexidad positiva favorece al tenedor: el precio sube más de lo que baja ante choques simétricos.

# Limitaciones y extensiones

- Vasicek permite tasas negativas y supone volatilidad constante. El modelo CIR ($\sigma\sqrt{r_t}$) evita lo primero; los modelos de Hull-White se calibran exactamente a la curva observada.
- Con un solo factor, todas las tasas de la curva se mueven de forma perfectamente correlacionada. Los modelos multifactoriales o de Nelson-Siegel capturan cambios de pendiente y curvatura.
- El precio de mercado del riesgo $\lambda$ se fijó en cero; con precios de bonos observados puede calibrarse.
- Los datos son simulados para validar el estimador; el README explica cómo usar series reales de Banxico (SIE).

# Conclusiones

El modelo de Vasicek ofrece un marco coherente para pasar de una serie histórica de tasas a la valuación de bonos. El estimador recupera los parámetros verdaderos con errores menores al 3.1 %, la fórmula cerrada coincide con Monte Carlo y el análisis de duración y convexidad cuantifica el riesgo de tasa de una cartera de renta fija. Estas herramientas son la base de la gestión de activos y pasivos de aseguradoras y fondos de pensiones, donde un error de pocos puntos base en la tasa se traduce en millones de pesos de pasivo.

# Referencias

- Brigo, D. y Mercurio, F. (2006). *Interest Rate Models: Theory and Practice* (2.ª ed.). Springer.
- Cox, J. C., Ingersoll, J. E. y Ross, S. A. (1985). A theory of the term structure of interest rates. *Econometrica*, 53(2), 385–407.
- Fabozzi, F. J. (2012). *Bond Markets, Analysis, and Strategies* (8.ª ed.). Pearson.
- Fisher, I. (1930). *The Theory of Interest*. Macmillan.
- Hull, J. C. (2022). *Options, Futures, and Other Derivatives* (11.ª ed.). Pearson.
- Vasicek, O. (1977). An equilibrium characterization of the term structure. *Journal of Financial Economics*, 5(2), 177–188.
