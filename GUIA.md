# Guía de preparación — Redes y Comunicaciones de Datos

> **Práctica:** [Laboratorios, ejercicios y soluciones](practicas/README.md).

> **Continuación:** [Manual ampliado, ejercicios y laboratorios adicionales](MANUAL-AMPLIADO.md).

Base: [SILABO.md](SILABO.md), 2026-2. Guía práctica no oficial. Recursos: [Cisco Networking Academy](https://www.netacad.com/), [Cisco Packet Tracer](https://www.netacad.com/cisco-packet-tracer), [RFC 791 IPv4](https://www.rfc-editor.org/rfc/rfc791), [RFC 8200 IPv6](https://www.rfc-editor.org/rfc/rfc8200). Packet Tracer recomendado, no nombrado expresamente en las capturas. Practica únicamente en redes propias/simuladas. Los nombres de interfaces pueden cambiar según modelo.

## Parte 1 — Semanas 1–4: OSI, IPv4 y VLSM

### 1.1 Conceptos
LAN local, WAN conecta redes alejadas, WLAN inalámbrica. Router reenvía paquetes entre redes, switch reenvía tramas según MAC, AP conecta clientes inalámbricos, ISP da conectividad. Cobre usa señales eléctricas, fibra luz, radio ondas electromagnéticas. Distingue ancho de banda, latencia, pérdida y rendimiento.
OSI: 7 aplicación (HTTP/DNS), 6 presentación (codificación), 5 sesión (diálogo), 4 transporte (TCP/UDP), 3 red (IP), 2 enlace (Ethernet/MAC), 1 física (bits). TCP/IP agrupa aplicación 5–7, transporte 4, internet 3, acceso 1–2. Encapsulación: datos→segmento/datagrama→paquete→trama→bits. Un router cambia cabecera de enlace por salto, reduce TTL y enruta por IP destino. Unicast uno a uno, broadcast a todos en dominio, multicast a grupo.

### 1.2 Direccionamiento
IPv4 32 bits, cuatro octetos 0–255. /p significa p bits de red, 32-p host; red=IP AND máscara. Broadcast red con bits host en 1; hosts usuales=2^(32-p)-2 (excepciones /31 y /32). 192.168.1.70/26: máscara 255.255.255.192, bloques 64, red .64, broadcast .127, hosts .65–.126. IP privada 10/8, 172.16/12, 192.168/16; no enrutable públicamente por sí sola. Gateway debe estar en subred local. FLSM: todas las subredes mismo tamaño. VLSM: tamaños diferentes, asignar de mayor a menor.

Ejercicio resuelto: 192.168.10.0/24, 60,30,14,2 hosts.
| Área | Red | Máscara | Rango | Broadcast |
|---|---|---|---|---|
| Ventas | .0/26 | 255.255.255.192 | .1–.62 | .63 |
| Sistemas | .64/27 | 255.255.255.224 | .65–.94 | .95 |
| Gerencia | .96/28 | 255.255.255.240 | .97–.110 | .111 |
| Enlace | .112/30 | 255.255.255.252 | .113–.114 | .115 |
Verifica alineación, no solapamiento y capacidad. FLSM para 4 redes de un /24: /26, redes .0,.64,.128,.192.
Práctica: 10.0.0.0/24, 100,50,25 hosts. Respuesta: 10.0.0.0/25, .128/26, .192/27; broadcasts .127,.191,.223.

### 1.3 Laboratorios 1–2
Topología R1—S1—PC1, R1—S2—PC2. PC1 192.168.1.10/24 GW .1, PC2 192.168.2.10/24 GW .1. Router:
```text
enable
configure terminal
hostname R1
interface g0/0
 ip address 192.168.1.1 255.255.255.0
 no shutdown
exit
interface g0/1
 ip address 192.168.2.1 255.255.255.0
 no shutdown
end
show ip interface brief
show ip route
copy running-config startup-config
```
Prueba ping a gateway, luego PC remoto, traceroute. Si falla: cable/puerto, estado, máscara, gateway, tabla de rutas, ACL. Captura configuración y pruebas; documenta inventario y costes estimados con fuente. PC1 simulacro: calcular VLSM, configurar router, conectar dos LAN y justificar.

## Parte 2 — Semanas 5–8: Ethernet, VLAN, inter-VLAN y Wi-Fi

Ethernet usa MAC de 48 bits; switch aprende MAC origen y puerto, si destino desconocido inunda dentro de VLAN. ARP resuelve IPv4 a MAC en red local; para remoto resuelve MAC del gateway. VLAN separa dominios de broadcast. Puerto access una VLAN; trunk 802.1Q transporta varias. Inter-VLAN requiere L3 (router o switch multicapa). STP (complementario) evita bucles L2. No confundir VLAN con subnet, aunque se suelen asociar.

### Laboratorios 3–4: router-on-a-stick
S1: PC1 Fa0/1 VLAN 10, PC2 Fa0/2 VLAN 20, Gi0/1 al router. IPs: 192.168.10.10/24 GW .1; 192.168.20.10/24 GW .1.
```text
enable
configure terminal
vlan 10
 name VENTAS
vlan 20
 name SISTEMAS
interface fa0/1
 switchport mode access
 switchport access vlan 10
interface fa0/2
 switchport mode access
 switchport access vlan 20
interface gi0/1
 switchport mode trunk
 switchport trunk allowed vlan 10,20
end
show vlan brief
show interfaces trunk
```
R1:
```text
configure terminal
interface g0/0
 no shutdown
interface g0/0.10
 encapsulation dot1Q 10
 ip address 192.168.10.1 255.255.255.0
interface g0/0.20
 encapsulation dot1Q 20
 ip address 192.168.20.1 255.255.255.0
end
show ip interface brief
```
Verifica ping entre VLAN; desconecta trunk o cambia ID para comprobar diagnóstico. Con switch multicapa se usarían SVI e ip routing (si admite). WLAN: SSID identifica red, canales, autenticación WPA2/WPA3 cuando disponible, contraseña fuerte, separar invitados, evitar WEP y redes abiertas para datos sensibles. En simulador, selecciona AP, conecta cliente por SSID y prueba conectividad. TB1: diseño de sedes, VLAN, tabla IP, diagrama y primeras pruebas; EA1 simulacro 90 min: VLSM + VLAN + inter-VLAN, 20 puntos (IP 6, L2 5, L3 5, evidencia 4).

## Parte 3 — Semanas 9–12: routing, transporte, servicios y WAN

### 3.1 Enrutamiento estático y dinámico
Tabla contiene red destino, prefijo, next hop/interfaz, origen/métrica. Se elige prefijo más largo. Ejemplo R1 LAN 192.168.1.0/24 y enlace 10.0.0.1/30; R2 LAN 192.168.2.0/24 enlace 10.0.0.2/30. Configura IPs y no shutdown en ambos.
R1: ip route 192.168.2.0 255.255.255.0 10.0.0.2
R2: ip route 192.168.1.0 255.255.255.0 10.0.0.1
Ruta por defecto: ip route 0.0.0.0 0.0.0.0 <next-hop>. Verifica rutas de ida y retorno. Para probar RIPv2 elimina rutas estáticas de laboratorio y configura:
```text
router rip
 version 2
 no auto-summary
 network 10.0.0.0
 network 192.168.1.0
```
En R2 usa network 192.168.2.0. RIP cuenta saltos, máximo 15, 16 inalcanzable. show ip protocols; show ip route. Configura passive-interface para LAN si procede. OSPF como ampliación opcional, no figura en sílabo revisado.

### 3.2 TCP/UDP y servicios
TCP orientado a conexión, fiable, ordenado, control de flujo; handshake SYN/SYN-ACK/ACK. UDP sin conexión ni entrega garantizada, menor sobrecarga. Puertos usuales: DNS 53 UDP/TCP, HTTP 80 TCP, HTTPS 443 TCP (HTTP/3 usa QUIC/UDP), FTP control 21 TCP, SSH 22 TCP, Telnet 23 TCP, SMTP 25 TCP, POP3 110 TCP. DNS traduce nombre a registros, DHCP asigna configuración automáticamente (complementario). FTP/Telnet sin cifrado en variantes tradicionales; preferir SSH/SFTP/HTTPS en redes reales.
Laboratorio: Server-PT IP fija, activar DNS y HTTP; añadir registro intranet.test a IP servidor, cliente DNS=servidor; abrir navegador y probar ping. Activa FTP de prueba con credenciales ficticias; evita transmitir credenciales reales. Diagnostica primero IP y luego DNS/servicio/puerto.

### 3.3 WAN y PPP
WAN: punto a punto, conexiones proveedor, tecnologías seriales o Ethernet según entorno. PPP encapsula y negocia enlace; LCP establece, NCP configura protocolos de red; PAP/CHAP históricos, no reemplazan cifrado moderno. Laboratorio serial si el dispositivo tiene módulos: configurar interfaces serial con /30, encapsulation ppp, clock rate en extremo DCE si necesario, no shutdown; verificar show interfaces serial. Conecta dos LAN y añade routing. PC2: hasta semana 12, practicar estático, RIP, servicios, WAN y ACL básica.

## Parte 4 — Semanas 13–16: ACL, IPv6, IoT y proyecto

ACL estándar filtra IPv4 origen; extendida origen/destino/protocolo/puerto. Primera coincidencia, deny implícito al final. Wildcard = 255.255.255.255 menos máscara (ej. /24 → 0.0.0.255). Dirección in/out respecto a interfaz. En red simulada, negar VLAN 10 a servidor 192.168.20.50 por HTTP y permitir resto:
```text
ip access-list extended WEB_RESTRICTION
 deny tcp 192.168.10.0 0.0.0.255 host 192.168.20.50 eq 80
 permit ip any any
interface g0/0.10
 ip access-group WEB_RESTRICTION in
```
Prueba HTTP bloqueado desde VLAN 10, ping y otras conexiones permitidas, show access-lists. Para retirar: no ip access-group WEB_RESTRICTION in. No aplicar a redes reales sin autorización y plan de recuperación.

IPv6 128 bits, hexadecimal, comprimir ceros consecutivos con :: una vez. 2001:db8:10:0:0:0:0:1→2001:db8:10::1. /64 habitual en LAN. Sin broadcast; multicast, link-local fe80::/10 y global unicast. Neighbor Discovery usa ICMPv6 en vez de ARP. Laboratorio: ipv6 unicast-routing; interface g0/0; ipv6 address 2001:db8:10::1/64; no shutdown. Segunda interfaz prefijo 2001:db8:20::/64. Hosts con IPs/gateway correspondientes; prueba ping IPv6. 2001:db8::/32 reservado para documentación.
IoT: sensor, actuador, gateway, red, plataforma y aplicación. Caso sensor de frío ficticio; segmenta IoT, acceso mínimo, inventario, actualizaciones, credenciales únicas. En Packet Tracer usa dispositivos IoT simulados; no afirmar que un sensor simulado equivale a medición real.

## Parte 5 — Proyecto, simulacros y diagnóstico
TB1 semana 7: empresa de dos sedes, VLSM, VLAN, diagrama lógico/físico, equipos, costes y conectividad inicial. TB2 semana 15: agrega WAN, enrutamiento, DNS/HTTP, ACL, IPv6, IoT y matriz de pruebas. DD1 semana 15: formato a confirmar; conserva bitácora personal y justificaciones. EB1 semana 16: simulacro integral, 120 min: IP 4, VLAN 4, routing 4, servicios/WAN 3, ACL/IPv6 3, evidencia 2. No son rúbricas oficiales.
Matriz mínima: origen/destino/protocolo/esperado/observado/captura. Prueba conectividad permitida y denegada, falla de enlace, DNS incorrecto, ruta ausente, máscara incorrecta, trunk incorrecto. Comandos: show running-config, show ip interface brief, show vlan brief, show interfaces trunk, show mac address-table, show ip route, show access-lists, ping, traceroute. Guarda .pkt local y configuración txt. Los laboratorios se describen pero no se ejecutaron en Packet Tracer en este turno.
Checklist: [ ] binario y VLSM sin calculadora; [ ] dos LAN; [ ] VLAN/inter-VLAN; [ ] routing estático y RIP; [ ] DNS/HTTP/PPP; [ ] ACL y wildcard; [ ] IPv6 e IoT; [ ] explicar OSI y TCP/UDP; [ ] dos simulacros ≥17/20.
