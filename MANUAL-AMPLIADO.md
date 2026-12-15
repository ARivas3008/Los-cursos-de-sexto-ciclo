# Cuaderno ampliado — Redes y Comunicaciones de Datos

Complementa [GUIA.md](GUIA.md), alineado a [SILABO.md](SILABO.md). Referencias: [Cisco Networking Academy](https://www.netacad.com/), [Cisco IOS IPv6](https://www.cisco.com/c/en/us/tech/ipv6/ipv6/index.html), [RFC 8200](https://www.rfc-editor.org/rfc/rfc8200), [RFC 1918](https://www.rfc-editor.org/rfc/rfc1918). Prácticas en Packet Tracer o entorno propio autorizado; no se crearon archivos .pkt ni se ejecutó el simulador aquí.

## 1. Binario, máscaras y cálculo sin memorizar
128,64,32,16,8,4,2,1 son pesos del octeto. 192=128+64=11000000; 170=128+32+8+2=10101010. Una máscara /27: 24 bits completos y 3 del último=224. Tamaño bloque 256-224=32; red de 192.168.4.77/27 es .64; broadcast .95; hosts .65–.94; 30 usables.
Máscaras: /25=128, /26=192, /27=224, /28=240, /29=248, /30=252 en último octeto. Para /20: 255.255.240.0, bloque 16 en tercer octeto. IP 172.16.37.10/20 → red 172.16.32.0, broadcast 172.16.47.255, rango 32.1–47.254, 4094 hosts. No asumir siempre /24.
FLSM: pide 6 subredes de 192.168.8.0/24: toma 3 bits (2³=8), /27, 30 hosts cada una; redes .0,.32,.64,.96,.128,.160,.192,.224.
VLSM: primero 2^h-2≥hosts; ordena de mayor a menor; asigna bloque alineado y comprueba último broadcast.
Ejercicio integrador: 10.20.0.0/23, 180,90,40,20,2 hosts.
| Área | Red | Hosts utilizables | Broadcast |
|---|---|---|---|
| A | 10.20.0.0/24 | 10.20.0.1–254 | 10.20.0.255 |
| B | 10.20.1.0/25 | 10.20.1.1–126 | 10.20.1.127 |
| C | 10.20.1.128/26 | 10.20.1.129–190 | 10.20.1.191 |
| D | 10.20.1.192/27 | 10.20.1.193–222 | 10.20.1.223 |
| WAN | 10.20.1.224/30 | 10.20.1.225–226 | 10.20.1.227 |
Quedan .228–.255 sin asignar (no necesariamente un solo bloque CIDR). Error típico: sumar hosts solicitados en vez de tamaño del bloque, causar solape.

## 2. Entender tráfico con OSI
PC1 192.168.10.10/24 quiere HTTP a 192.168.20.50. Primero decide destino remoto por máscara; ARP broadcast pregunta MAC del gateway; switch difunde solo VLAN; router recibe trama, quita encabezado L2, reduce TTL, consulta ruta y reencapsula hacia destino. IP origen/destino se mantienen salvo NAT; MAC cambia por enlace. TCP conecta al puerto 80 y usa puerto efímero cliente. Si se usa nombre, DNS debe resolverlo antes. Usa Simulation Mode para filtrar ARP, ICMP, DNS, TCP y HTTP; observa encapsulación y PDU. Pregunta: ¿por qué ping funciona pero HTTP no? Servicio caído, ACL de puerto o aplicación, no necesariamente falta ruta.

## 3. Laboratorio integral de dos sedes
### Topología y direccionamiento
```mermaid
flowchart LR
PC1[PC Ventas] --- S1[SW1]
PC2[PC Sistemas] --- S1
S1 ---|trunk| R1[R1 Lima]
R1 ---|10.0.0.0/30| R2[R2 Sede]
R2 --- S2[SW2]
S2 --- PC3[PC Sede]
S2 --- SV[Servidor DNS HTTP]
```
| Dispositivo | Interfaz/Red | IP | Gateway |
|---|---|---|---|
| PC1 | VLAN10 | 192.168.10.10/24 | .1 |
| PC2 | VLAN20 | 192.168.20.10/24 | .1 |
| R1 | G0/0.10 | 192.168.10.1/24 | — |
| R1 | G0/0.20 | 192.168.20.1/24 | — |
| R1 | G0/1 | 10.0.0.1/30 | — |
| R2 | G0/1 | 10.0.0.2/30 | — |
| R2 | G0/0 | 192.168.30.1/24 | — |
| PC3 | LAN sede | 192.168.30.10/24 | .1 |
| Server | LAN sede | 192.168.30.50/24 | .1 |
Sustituye nombres de interfaz por los del modelo. Configura switches en modo privilegiado:
```text
conf t
hostname SW1
vlan 10
 name VENTAS
vlan 20
 name SISTEMAS
interface fa0/1
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
interface fa0/2
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
interface gi0/1
 switchport mode trunk
 switchport trunk allowed vlan 10,20
end
show vlan brief
show interfaces trunk
```
R1:
```text
conf t
hostname R1
interface g0/0
 no shutdown
interface g0/0.10
 encapsulation dot1Q 10
 ip address 192.168.10.1 255.255.255.0
interface g0/0.20
 encapsulation dot1Q 20
 ip address 192.168.20.1 255.255.255.0
interface g0/1
 ip address 10.0.0.1 255.255.255.252
 no shutdown
ip route 192.168.30.0 255.255.255.0 10.0.0.2
end
```
R2:
```text
conf t
hostname R2
interface g0/0
 ip address 192.168.30.1 255.255.255.0
 no shutdown
interface g0/1
 ip address 10.0.0.2 255.255.255.252
 no shutdown
ip route 192.168.10.0 255.255.255.0 10.0.0.1
ip route 192.168.20.0 255.255.255.0 10.0.0.1
end
```
SW2 usa una VLAN de acceso común para PC3/Server/R2 en este ejemplo. Prueba: PC1→GW→PC2→10.0.0.2→PC3→Server. Si no llega, inspecciona ida/retorno. show ip route: C conectada, L local, S estática, R RIP. La ruta más específica gana; distancia administrativa compara fuentes para mismo prefijo; métrica compara rutas dentro del protocolo.
### Cambiar a RIP
Quita las tres rutas estáticas anteriores con no ip route y mismos argumentos. R1:
```text
router rip
 version 2
 no auto-summary
 network 10.0.0.0
 network 192.168.10.0
 network 192.168.20.0
 passive-interface g0/0.10
 passive-interface g0/0.20
```
R2: network 10.0.0.0, network 192.168.30.0, passive-interface g0/0. show ip protocols y show ip route; espera convergencia. No configures RIP como protocolo óptimo moderno por defecto: es objetivo del sílabo. OSPF solo ampliación.

## 4. Servicios y WAN
Server-PT: Desktop IP Configuration según tabla, Services DNS on, A record portal.demo.test→192.168.30.50, HTTP on, página de prueba, FTP con usuario ficticio si el laboratorio lo requiere. En PC fija DNS 192.168.30.50, abre portal.demo.test. Verifica también por IP: IP funciona/nombre falla significa problema DNS probable.
Correo: SMTP envío, POP3 recuperación en escenario de simulación; configura dominio ficticio y dos cuentas. SSH en router (si IOS admite): hostname, ip domain-name lab.test, usuario local con secret ficticio, crypto key generate rsa (tamaño compatible), ip ssh version 2, line vty 0 4, login local, transport input ssh. No emplear contraseña de ejemplo en producción. Telnet transmite en claro; úsalo únicamente para contrastar protocolos en simulación.
PPP: reemplaza enlace Ethernet entre routers por módulos seriales compatibles. Mantén /30, cambia interfaz y usa encapsulation ppp en ambos. Identifica DCE mediante show controllers serial y aplica clock rate si corresponde. Verifica show interfaces serial; up/down suele apuntar a encapsulación, reloj o protocolo, down/down físico o administrativamente apagado. PPP LCP/NCP; no garantiza cifrado.

## 5. Seguridad, ACL, IPv6 e IoT
Regla: Ventas puede ping y DNS, no HTTP al servidor; Sistemas permitido. En R1:
```text
conf t
ip access-list extended VENTAS_WEB
 deny tcp 192.168.10.0 0.0.0.255 host 192.168.30.50 eq 80
 permit ip any any
interface g0/0.10
 ip access-group VENTAS_WEB in
end
show access-lists
```
Matriz: PC1→Server ping sí; PC1→portal HTTP no; PC2→portal HTTP sí; PC1→DNS sí. Si HTTPS está habilitado, no lo bloquea esta regla: agrega puerto443 si política lo exige. Máscara wildcard /26=0.0.0.63. ACL estándar solo origen; extendida admite destino y protocolo. Ubica extendida cerca de origen cuando adecuado; estándar cerca destino para evitar bloquear acceso a otras redes. ACL evalúa primera coincidencia, deny implícito. No confundir filtro sin estado con firewall de estado.
IPv6: habilitar ipv6 unicast-routing. R1 subinterfaces 2001:db8:10::1/64, 2001:db8:20::1/64; enlace R1 2001:db8:0:1::1/64 y R2 ::2/64 del mismo prefijo; R2 LAN 2001:db8:30::1/64. Rutas: R1 ipv6 route 2001:db8:30::/64 2001:db8:0:1::2; R2 ipv6 route 2001:db8:10::/64 2001:db8:0:1::1 y análoga para 20. Hosts IP ::10 y gateway ::1 de su prefijo. ACL IPv4 no filtra IPv6: define políticas separadas. RIPv2 solo IPv4. No bloquear ICMPv6 indiscriminadamente, necesario para ND.
IoT: coloca dispositivos sensores en VLAN30 separada (otro ID si ya usado), gateway, servicio de registro simulado. Autoriza solo tráfico requerido al servidor, bloquea administración desde invitados. Evalúa amenaza credenciales por defecto, datos sin protección, firmware obsoleto; mitigación segmentación, autenticación, cifrado, actualizaciones. Documenta limitaciones de simulación.

## 6. Laboratorios de averías
1 PC1 máscara /16 por error: puede tratar destino 192.168.20.10 como local; ARP no llega a otra VLAN. Solución /24.
2 SW1 Fa0/2 en VLAN10: revisar show vlan brief y corregir access vlan20.
3 trunk solo permite10: revisar show interfaces trunk y permitir10,20.
4 R2 sin ruta a VLAN20: añadir retorno o comprobar RIP.
5 DNS apunta a IP incorrecta: prueba IP directa y corrige DNS.
6 ACL deny ip any any antes de permit: revisar orden, crea reglas específicas y valida.
7 enlace administrativamente down: show ip interface brief, no shutdown tras verificar cable/configuración.
8 PPP en un lado y HDLC en otro: igualar encapsulación.
9 gateway de host incorrecto: probar destino local y remoto; corrige gateway.
10 interfaz IPv6 sin routing global: revisar show ipv6 route e ipv6 unicast-routing.
En cada caso captura antes/después, causa raíz y resultado de prueba. No inventar capturas. Guarda configuraciones con copy running-config startup-config.

## 7. Simulacros y evaluación
PC1 60 min: máscara de IP /20 (4), VLSM /23 (8), topología dos LAN (5), evidencia (3). Soluciones secciones 1 y GUIA.
EA1 90 min: topología R1/SW1 con dos VLAN, segmentación VLSM adaptada y conectividad; 6 IP, 6 configuración, 4 pruebas, 4 explicación. PC2 90 min: dos sedes, RIP/estático, servidor DNS/HTTP y PPP, pruebas; 5 routing, 5 servicios, 5 WAN, 5 diagnóstico.
EB1 120 min: laboratorio integral secciones 3–5 sin mirar, agrega política ACL distinta, IPv6 e IoT. 4 direccionamiento, 4 VLAN, 4 routing, 4 servicios/seguridad, 4 evidencia. TB1: diagramas, tabla IP, inventario, avance funcional; TB2: implementación acumulada y matriz de pruebas; DD1: formato oficial pendiente, redacta justificación y aporte individual para práctica.
Plan 12 laboratorios: binario; dos LAN; switching; VLAN; inter-VLAN; estático; RIP; DNS/HTTP; PPP; ACL; IPv6; IoT y fallos. Completa desde cero y repite con IP y VLAN diferentes.
