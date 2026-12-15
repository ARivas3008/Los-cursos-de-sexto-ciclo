# Guía de preparación — Estadística Aplicada I

> **Práctica:** [Laboratorios, ejercicios y soluciones](practicas/README.md).

> **Continuación:** [Manual ampliado, ejercicios y laboratorios adicionales](MANUAL-AMPLIADO.md).

Base: [SILABO.md](SILABO.md), UPC 2026-2. Ejercicios propios; usa el método y convención que indique el docente. Recursos: [OpenStax Introductory Statistics 2e](https://openstax.org/books/introductory-statistics-2e/pages/1-introduction), capítulos 1–7; [R](https://www.r-project.org/), [R Commander](https://socialsciences.mcmaster.ca/jfox/Misc/Rcmdr/), [Excel](https://support.microsoft.com/excel). Objetivo: interpretar, calcular y justificar decisiones, no solo aplicar fórmulas.

## Parte 1 — Semanas 1–5: estadística descriptiva (Control 1)

### 1.1 Conceptos y variables
Población: conjunto objetivo; muestra: subconjunto observado; unidad elemental: cada objeto observado; dato: valor de una variable. Parámetro describe población (mu, sigma); estadístico describe muestra (x̄,s). Cualitativa nominal sin orden (SO), ordinal con orden (satisfacción); cuantitativa discreta (errores), continua (latencia). Intervalo: diferencias significativas sin cero absoluto (°C); razón: cero significativo (ms). Ejemplo: 2000 tickets de soporte, 100 seleccionados; cada ticket es unidad; tiempo de solución continuo y prioridad ordinal.

### 1.2 Tablas y gráficos
Frecuencia absoluta fi, relativa hi=fi/n, acumulada Fi=Σfi (solo si categorías tienen orden). Pareto: ordenar causas de mayor frecuencia y acumular porcentaje. Tablas cruzadas: compara proporciones por fila o columna según pregunta. Gráfico de barras para categorías, circular para composición, bastones para discreta, histograma para continua (altura densidad si intervalos desiguales), polígono con marcas de clase, ojiva acumulada.

Ejemplo: incidencias 12 login, 8 pago, 5 red. Total 25; porcentajes 48%,32%,20%; acumulados 48%,80%,100%. Priorizar login y pago explica 80% de eventos observados, no prueba causas. En Excel crea tabla dinámica con conteo y porcentajes; en R: table(tipo); prop.table(table(tipo)); barplot(sort(table(tipo),decreasing=TRUE)).

Para intervalos [0,10), [10,20), [20,30) con fi 2,5,3: marcas 5,15,25; media agrupada aproximada=(10+75+75)/10=16. No confundir marcas con datos exactos.

### 1.3 Tendencia central y posición
Media x̄=Σxi/n; ponderada=Σwixi/Σwi; mediana ordena y toma centro; moda es valor más frecuente. Media afectada por extremos, mediana robusta. Percentil p es un valor de posición; cuartiles P25/P50/P75 y deciles P10...P90. Acordar método de interpolación (Excel INC/EXC y R pueden diferir).

Datos de latencia (ms): 10,12,12,16,20. Media=14, mediana=12, moda=12. Si notas 15 (40%) y 18 (60%): ponderada=16.8. Con método inclusivo, Q1=12,Q3=16. R: mean(x); median(x); quantile(x,c(.25,.5,.75),type=7). Excel: PROMEDIO, MEDIANA, MODA.UNO, CUARTIL.INC, PERCENTIL.INC.

### 1.4 Dispersión y asimetría
Rango=max-min. Varianza poblacional σ²=Σ(xi-μ)²/N; muestral s²=Σ(xi-x̄)²/(n-1); desviación estándar raíz de varianza. CV=100s/x̄, útil para escala de razón y media positiva. IQR=Q3-Q1; valores más allá de Q1-1.5 IQR o Q3+1.5 IQR son potenciales atípicos. Boxplot muestra mediana, cuartiles y bigotes según convención; no siempre mínimo/máximo. Asimetría positiva cola derecha, negativa cola izquierda; media vs mediana orienta pero no prueba asimetría.

Ejemplo anterior: desviaciones -4,-2,-2,2,6; cuadrados suman 64; s²=16; s=4; CV=28.57%; rango=10; IQR=4. Límites 6 y 22: ningún dato fuera. Excel VAR.S, DESVEST.M; R var(x); sd(x); boxplot(x). Reportar unidad: varianza ms², desviación ms.

### 1.5 Laboratorio control 1
Copia una tabla CSV con columnas id,latencia_ms,tipo,prioridad: 1,10,login,alta; 2,12,pago,media; 3,12,login,baja; 4,16,red,alta; 5,20,pago,media. En Excel usa tabla dinámica; en R guarda datos.csv y ejecuta:
```r
d <- read.csv("datos.csv")
x <- d$latencia_ms
summary(x); sd(x); var(x); quantile(x)
table(d$tipo); prop.table(table(d$tipo))
hist(x); boxplot(x)
```
R Commander: instala con install.packages("Rcmdr"); library(Rcmdr), importa CSV y usa Estadísticos/Resúmenes y Gráficas. R requiere entorno gráfico compatible.
Simulacro 60 min: clasifica variables, calcula resumen de 4,6,6,8,11, interpreta gráfico y propone decisión. Respuestas: media 7, mediana/moda 6, varianza muestral 7, desviación √7≈2.646, rango 7. Practica explicar por qué una muestra sesgada no permite generalizar.

## Parte 2 — Semanas 6–10: probabilidad y distribuciones

### 2.1 Eventos, condicional y Bayes
P(A∪B)=P(A)+P(B)-P(A∩B); complemento 1-P(A). P(A|B)=P(A∩B)/P(B). Independencia si P(A∩B)=P(A)P(B), no equivale a incompatibilidad. Probabilidad total suma P(A|Bi)P(Bi); Bayes P(Bi|A)=P(A|Bi)P(Bi)/P(A).
Ejemplo: servidor A recibe 60% tráfico, error 2%; B 40%, error 5%. P(error)=.6*.02+.4*.05=.032. P(B|error)=.02/.032=.625. Interpretación: 62.5% de errores provienen de B según modelo.

### 2.2 Variables aleatorias
Una variable discreta tiene valores contables y una función de masa con suma 1. E(X)=Σxp(x); Var=E(X²)-E(X)². Continua: probabilidades son áreas bajo densidad, P(X=x)=0. Distingue P(X=x), P(X≤x), P(X≥x).

Binomial: n ensayos independientes, probabilidad p constante. P(X=k)=C(n,k)p^k(1-p)^(n-k); media np, varianza np(1-p). Ejemplo n=10,p=.1: P(X=0)=.9^10≈.34868; al menos uno=.65132. R dbinom(0,10,.1); pbinom(0,10,.1); Excel DISTR.BINOM.N(0;10;0,1;FALSO).

Poisson: tasa λ para intervalo, sucesos independientes y tasa constante en modelo básico. P(X=k)=e^-λ λ^k/k!; media y varianza λ. 3 errores/h: P(0)=e^-3≈.04979; P(al menos 1)=.95021. Para 2h λ=6. R dpois(0,3); ppois(0,3). Excel POISSON.DIST según idioma/version.

Exponencial: tiempo entre eventos Poisson; tasa λ, media 1/λ; P(X>t)=e^-λt. Si promedio 5 min, λ=.2/min; P(esperar >10)=e^-2≈.13534. R pexp(10,rate=.2,lower.tail=FALSE).

Normal: X~N(μ,σ²); z=(x-μ)/σ. Si latencia μ=100,σ=15: P(X<130)=Φ(2)≈.97725; P(X>130)≈.02275. Percentil 95=100+1.64485*15≈124.67. R pnorm(130,100,15); qnorm(.95,100,15). Excel DISTR.NORM.N, INV.NORM.N según idioma. Revisar nombre de función en instalación; en inglés NORM.DIST, NORM.INV, BINOM.DIST, POISSON.DIST, EXPON.DIST.

### 2.3 Decidir distribución
Número de éxitos de n intentos: binomial. Conteo de llegadas en intervalo: Poisson. Tiempo entre llegadas: exponencial. Medición continua aproximadamente simétrica: normal. Verifica hipótesis, unidades y parámetro; no elijas por palabra aislada. Para probabilidad acumulada de 3 o más discretos, usa 1-F(2), no 1-F(3).

## Parte 3 — Semanas 11–16: distribución muestral y muestreo

Media muestral tiene media μ, error estándar σ/√n (muestras independientes); TLC aproxima normal si n suficiente y varianza finita. No afirma que los datos originales sean normales. Ejemplo μ=100,σ=20,n=25: SE=4. P(X̄>108)=1-Φ(2)≈.02275. Si población normal, distribución de media es normal para cualquier n.
Tamaño para media: n0=(zσ/E)^2; para proporción n0=z²p(1-p)/E² (p=.5 si desconocida y se quiere conservador). Redondea hacia arriba. Si muestreo sin reemplazo de población finita N, n=Nn0/(N+n0-1), cuando corresponda. Ejemplo 95%, σ=20,E=5: 61.47→62. Proporción 95%, E=.05: 384.16→385.
Muestreo aleatorio simple: selecciona unidades al azar; sistemático: inicio aleatorio y cada k≈N/n, cuidado periodicidad; estratificado: separa grupos y asigna proporcionalmente n_h=nN_h/N (ajusta redondeos). Ejemplo N=1000, 600 web, 400 móvil; n=100: 60 y 40. R sample(seq_len(1000),100); set.seed para reproducibilidad, no elijas casos para favorecer resultado.

Simulacro control 2: Bayes del servidor anterior, X~Bin(5,.2) P(X≥1)=.67232; Poisson λ=2 P(X=1)=2e^-2≈.27067; exponencial tasa .5 P(X>3)=.22313; normal μ=50,σ=10 P(X<60)=.84134; media n=25 P(X̄>54)=.02275. Explicar por qué el denominador del z muestral es SE. Tamaño y métodos de muestreo se desarrollan también después del control; prepararlos para ZB.

## Parte 4 — Evaluaciones y proyecto

DD1 30%: control semana 6 (25%) y tareas 1–4 (5%); registro semana 9. DD2 30%: control semana 12 (22%), tareas 5–11 (5%), actividades grupales semanas 5/9 (3%); registro semana 15. ZB 40%: informe grupal semana 14 (15%) y sustentación individual semanas 14–15 (25%), registro semana 16. Avance semana 7. No recuperables; 75% asistencia para ZB.

Proyecto: evaluar tiempo de respuesta de una API en entorno de prueba. Define población (peticiones en periodo), unidad, variables, hipótesis descriptivas y método de muestreo. Recoge datos sin información personal; identifica fuente y limitaciones; no fabriques datos como reales. Muestra tablas de frecuencia, gráficos, medidas y comparación; ajusta una distribución solo si justificas supuestos; calcula tamaño muestral y explica muestreo; presenta decisión y limitaciones. Entregables: CSV anonimizado, Excel, script R, informe y video de práctica. Preguntas de defensa: ¿por qué mediana?, ¿qué significa CV?, ¿de dónde salió n?, ¿qué sesgo puede existir?, ¿qué significan las probabilidades?

Checklist: [ ] calcular manualmente y con Excel/R; [ ] explicar gráficos; [ ] seleccionar distribución correcta; [ ] Bayes; [ ] TLC; [ ] tamaño y muestreo; [ ] explicar proyecto sin leer; [ ] dos controles de práctica ≥17/20. Ejercicios no oficiales, comandos R/Excel no ejecutados aquí.
