# Matriz de pruebas y retos
| Prueba | Esperado antes ACL | Observado (rellenar) |
|---|---|---|
| PC1 ping gateway | éxito | |
| PC1 ping PC2 | éxito | |
| PC1 ping servidor | éxito | |
| PC2 HTTP portal.demo.test | éxito | |
| PC1 HTTP después ACL | bloqueado | |
| PC1 DNS después ACL | éxito | |
Retos: A1 divide 172.16.0.0/24 para 100,50,25,2 hosts. A2 explica MAC vs IP por salto. A3 convierte trunk a solo VLAN10 y diagnostica. A4 elimina ruta retorno R2. A5 reemplaza estático por RIPv2. A6 agrega ACL que niegue HTTP de VLAN10 al servidor, permita resto. A7 crea red IPv6 /64 por VLAN y rutas entre sedes. A8 reemplaza enlace por PPP serial compatible. A9 separa IoT en VLAN propia. A10 documenta 3 fallos con capturas reales. Usa los capítulos 3–6 del manual para comandos. No se han ejecutado pruebas del simulador; completa columna Observado.
