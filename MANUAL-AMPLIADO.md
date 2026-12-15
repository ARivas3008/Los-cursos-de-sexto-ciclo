# Cuaderno ampliado — Estadística Aplicada I

Complementa [GUIA.md](GUIA.md). Casos originales con datos ficticios. Referencia abierta verificada: [OpenStax cap. 2](https://openstax.org/books/introductory-statistics-2e/pages/2-introduction), [cap. 4](https://openstax.org/books/introductory-statistics-2e/pages/4-introduction), [cap. 6](https://openstax.org/books/introductory-statistics-2e/pages/6-introduction), [cap. 7](https://openstax.org/books/introductory-statistics-2e/pages/7-introduction). Sigue la secuencia del [sílabo](SILABO.md), no incluye inferencia avanzada como obligación.

## 1. Dataset de práctica y análisis descriptivo
Copia en datos.csv (valores inventados, no mediciones):
```csv
id,canal,tipo,prioridad,latencia_ms,errores
1,web,login,alta,80,0
2,movil,pago,media,90,1
3,web,login,baja,100,0
4,movil,red,alta,110,2
5,web,pago,media,120,1
6,movil,login,baja,130,0
7,web,red,alta,140,2
8,movil,pago,media,150,1
9,web,login,baja,160,0
10,movil,red,alta,170,3
```
Unidad: petición registrada. canal/tipo nominal; prioridad ordinal; latencia continua de razón (registrada en enteros), errores discreta. Si fueron seleccionadas solo peticiones fallidas, no representan todo tráfico. Define población antes de elegir muestra.

### Tablas y gráficos
Tipo: login 4 (40%), pago 3 (30%), red 3 (30%). Pareto login→pago→red, acumulado 40%,70%,100%. Tabla cruzada: web login3,pago1,red1; móvil login1,pago2,red2. P(login|web)=3/5=.60; P(web|login)=3/4=.75. No intercambiarlas.
Latencia agrupada: [80,110):3; [110,140):3; [140,180):4. Marca 95,125,160; media agrupada=(285+375+640)/10=130, distinta de exacta 125. Como anchuras 30,30,40, usar densidad de frecuencia 3/30,3/30,4/40 en histograma para que áreas representen frecuencia. Ojiva con límites superiores 110,140,180 y acumuladas 3,6,10. Para datos no agrupados, media exacta siempre preferible.

### Resumen numérico paso a paso
Suma=1250, n=10, x̄=125. Mediana=(120+130)/2=125. Sin moda única (todos distintos). Rango=170-80=90.
Desviaciones -45,-35,-25,-15,-5,5,15,25,35,45. Suma de cuadrados=8250. Varianza muestral=8250/9=916.6667; s≈30.2765; CV≈24.22%. Varianza poblacional si estos 10 constituyen población=825.
Cuartiles inclusivos: posición 1+(n-1)p. Q1 posición 3.25→102.5; Q3 posición 7.75→147.5. IQR=45. Límites=35 y 215, sin atípicos. P90 posición 9.1→161. Decil 9=P90. Boxplot de R puede usar bisagras distintas; documenta el método.
Comparación: equipo A media 100 s=20 CV20%; B media 200 s=30 CV15%. B es relativamente menos variable aunque su desviación absoluta es mayor. CV inapropiado con media cero o escalas sin cero absoluto.

### Excel y R
En Excel importa CSV y verifica delimitador y tipos. Con latencias en E2:E11:
PROMEDIO(E2:E11), MEDIANA, VAR.S, DESVEST.M, CUARTIL.INC(E2:E11;1), PERCENTIL.INC(E2:E11;0,9). Nombres y separadores dependen del idioma. CV=DESVEST.M(...)/PROMEDIO(...), formato porcentaje. Inserta tabla dinámica (filas tipo, columnas canal, valores recuento id), muestra % del total de fila. Para Pareto ordena frecuencia, añade columna acumulada y gráfico combinado. Para histograma de anchos distintos calcula densidades manualmente. No usar gráfico circular para variable continua.
```r
d <- read.csv("datos.csv")
x <- d$latencia_ms
stopifnot(nrow(d)==10, !anyNA(x))
table(d$tipo); table(d$canal,d$tipo)
prop.table(table(d$canal,d$tipo),1)
mean(x); median(x); var(x); sd(x)
100*sd(x)/mean(x)
quantile(x,c(.25,.75,.9),type=7)
hist(x,breaks=c(80,110,140,180),right=FALSE,freq=FALSE)
boxplot(x,horizontal=TRUE)
```
R Commander: importa datos, inspecciona tipos, selecciona dataset activo, genera resúmenes y gráficos; guarda script de comandos para reproducir. No limitarse a captura sin interpretación.

## 2. Probabilidades: desarrollo completo
Ejemplo tabla de 200 peticiones: 120 web (12 errores), 80 móvil (16 errores). Sea E error, M móvil.
P(E)=28/200=.14; P(M)=.4; P(E∩M)=16/200=.08; P(E|M)=16/80=.20; P(M|E)=16/28=.5714; P(E∪M)=.14+.4-.08=.46. No independientes: .14*.4=.056 ≠ .08. P(no E)=.86.
Bayes: 3 proveedores A/B/C con participaciones .5,.3,.2 y fallas .01,.04,.05. P(F)=.005+.012+.010=.027. P(C|F)=.010/.027=.37037; P(B|F)=.44444. Aunque C tiene mayor tasa, B origina más fallas esperadas. Diferencia entre tasa condicional y aporte total.
Combinatoria auxiliar: C(n,k)=n!/[k!(n-k)!]. Elegir 2 de 5=10; orden no importa. Si importa, 5*4=20.

## 3. Distribuciones: recetas y ejemplos nuevos
### Binomial
15 solicitudes independientes, p=.08 error. P(X=2)=C(15,2)*.08²*.92^13≈.2273. P(X≥1)=1-.92^15≈.7137. P(X≤2)=sumatoria k=0..2. R: dbinom(2,15,.08); pbinom(2,15,.08); 1-dbinom(0,15,.08). Media 1.2, varianza 1.104. Si probabilidad cambia por servidor o las solicitudes dependen entre sí, cuestiona modelo.
### Poisson
Llegan 6 tickets en 30 min en promedio. En 10 min λ=2. P(X=3)=e^-2*8/6≈.18045; P(X≥2)=1-e^-2*(1+2)≈.59399. En R dpois(3,2); ppois(1,2,lower.tail=FALSE). No mantener λ=6 al cambiar intervalo.
### Exponencial
Tiempo medio entre tickets 5 min → tasa .2/min. P(T≤3)=1-e^(-.6)=.45119. P(3<T<8)=e^(-.6)-e^(-1.6)=.34692. Percentil 90=-ln(.1)/.2=11.5129 min. R pexp(8,.2)-pexp(3,.2); qexp(.9,.2). Propiedad sin memoria bajo supuesto exponencial.
### Normal
Latencia N(200,40²). P(160<X<260)=Φ(1.5)-Φ(-1)≈.77454. Umbral para 95% de respuestas=200+1.64485*40≈265.79ms. P(X>280)=1-Φ(2)=.02275. R pnorm(260,200,40)-pnorm(160,200,40); qnorm(.95,200,40). En Excel NORM.DIST/INV (localiza nombre). No introducir varianza 1600 en argumento de desviación 40.
Tabla guía: exacto discreto d*, acumulado p*, percentil q*, simulado r* (R). Para P(X≥k) discreta usa cola de k-1; para continua P(X≥k)=P(X>k). En práctica redondea al final.

## 4. Distribución muestral y selección de muestra
Si media poblacional 200, sigma40, n=64, SE=5. P(media>210)=1-Φ(2)=.02275. Para una sola observación P(X>210)=1-Φ(.25)≈.40129: no confundir. Para 95% de medias centrales, intervalo de comportamiento de X̄: 200±1.96*5=[190.2,209.8], no intervalo de confianza calculado desde una muestra.
Para tamaño de muestra de media, confianza 95%, desviación previa 40, error máximo 8: n0=(1.96*40/8)^2=96.04→97. Si N=500 y muestreo simple sin reemplazo, corrección n=500*96.04/(500+96.04-1)≈80.7→81 (usando n0 sin redondear). Para proporción estimada .2, E=.04: n0=1.96²*.2*.8/.04²=384.16→385. Si p desconocida .5: 600.25→601. Usar estimación previa justificada.
Estratos: N=1200, 720 web, 360 móvil, 120 otro; n=200 → 120,60,20. Sistemático N=1200,n=200,k=6; inicio 4, selecciona 4,10,16…1198; si patrón de datos coincide con k, riesgo de sesgo. Aleatorio simple: lista completa de IDs y sample sin reemplazo. Evita conveniencia disfrazada de aleatorio.
```r
set.seed(42)
ids <- sample(1:1200,200,replace=FALSE)
stopifnot(length(unique(ids))==200)
set.seed(42)
means <- replicate(5000,mean(rexp(64,rate=1/200)))
mean(means); sd(means); hist(means)
```
Simulación muestra aproximación del TLC; con exponencial media200, sigma200, SE25. No esperar coincidencia exacta por azar.

## 5. Dos controles de práctica
Control 1 (60 min, 20 puntos): (4) variables del dataset; (4) tabla cruzada y Pareto; (4) media y mediana de 2,4,4,6,9; (4) varianza y CV; (4) cuartiles inclusivos y atípicos. Clave: media5, mediana4, suma cuadrados28, s²7, s≈2.646, CV52.92%; Q1=4,Q3=6, IQR2, límites1 y9, 9 no supera límite. Interpreta cada resultado.
Control 2 (75 min, 20 puntos): (4) Bayes con A/B/C del capítulo 2; (4) binomial 12,p=.1 al menos uno; (4) Poisson λ=4 exactamente 2; (4) exponencial media4 esperar más de 6; (4) normal muestral μ100,σ20,n25 media menor de 92. Clave: .37037; 1-.9^12=.71757; 8e^-4=.14653; e^-1.5=.22313; Φ(-2)=.02275. Escribe hipótesis y unidades, no solo número.

## 6. Trabajo final: plantilla de investigación
Pregunta: ¿qué canal muestra mayor dispersión de latencia en un periodo de prueba? Define población, marco, método y tamaño; recoge datos reales en entorno autorizado o etiqueta simulados. Informe: problema, objetivos, variables, metodología, tablas, gráficos, interpretación, probabilidades con supuestos, muestreo, conclusiones y limitaciones. Adjunta CSV, Excel con fórmulas visibles, script R y fuentes. Sustentación: explica diferencia media/mediana, por qué elegir distribución, qué significa un percentil, cómo garantizaste aleatoriedad, cómo cambiaría conclusión con datos faltantes. No inventar entrevistas ni resultados.

## 7. Corrección de precisión y plan
Distribuye semanas 1–5 descriptiva, 6 control 1, 7–11 probabilidad/TLC, 12 control 2, 13 muestreo, 14–15 informe y defensa, 16 revisión. Las semanas reales de registro y pesos se mantienen en SILABO.md. Los números son ejemplos calculados; R y Excel no fueron ejecutados en este entorno. Verifica aproximaciones con las funciones indicadas.
