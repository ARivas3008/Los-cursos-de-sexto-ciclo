# Laboratorio Python y preparación práctica

Ejecuta desde esta carpeta: python -m unittest -v (Python 3, sin dependencias externas). El módulo implementa 9 funciones; las pruebas verifican búsqueda, grafos, MST, caminos mínimos, flujo y mochila. En ejecución local de una copia idéntica el 15/12/2026: 7 pruebas pasaron, incluyendo 30 redes contrastadas contra corte mínimo exhaustivo y 30 mochilas contra enumeración. No es evidencia de pruebas sobre todas las entradas posibles.

## Cómo practicar
1. Lee los contratos: grafos por diccionario con todos los vértices como claves; aristas Kruskal (peso,u,v), Bellman/Floyd (u,v,peso); maxflow matriz cuadrada de capacidades no negativas, origen distinto de destino; mochila pesos enteros positivos y capacidad no negativa.
2. Escribe una versión propia sin consultar algorithms.py y corre las pruebas.
3. Agrega casos de aristas paralelas, grafo vacío donde aplique, vértices aislados y ciclos negativos. SCC recursivo requiere profundidad compatible con Python. maxflow usa matriz, no la implementación óptima por listas.
4. Los algoritmos Prim, Dinic y Johnson adicionales están en MANUAL-AMPLIADO.md; conviértelos en funciones y añade pruebas comparativas.
5. Documenta invariante, complejidad temporal y espacial, traza, límites y resultado.
6. Resuelve EJERCICIOS.md antes de consultar SOLUCIONES.md. Rúbricas propias; no evaluaciones oficiales.
