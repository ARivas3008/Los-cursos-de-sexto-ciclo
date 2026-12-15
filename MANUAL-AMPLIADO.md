# Manual ampliado — Fundamentos de Arquitectura de Software

Complementa [GUIA.md](GUIA.md) y respeta las cuatro unidades del [sílabo 2026-2](SILABO.md). Casos ficticios, no rúbricas oficiales. Recursos consultados: [Azure patrones cloud](https://learn.microsoft.com/en-us/azure/architecture/patterns), [Saga](https://learn.microsoft.com/es-es/azure/architecture/patterns/saga), [Circuit Breaker](https://learn.microsoft.com/azure/architecture/patterns/circuit-breaker), [patrones de microservicios](https://learn.microsoft.com/en-us/azure/architecture/microservices/design/patterns). Referencias para practicar: [C4](https://c4model.com/), [RabbitMQ](https://www.rabbitmq.com/tutorials), [Terraform](https://developer.hashicorp.com/terraform/docs).

## 1. Cómo resolver un caso de arquitectura
Caso transversal: una plataforma de reservas de transporte recibe solicitudes, asigna vehículo y notifica al cliente. Equipo de 5 desarrolladores, inicialmente 100 solicitudes/minuto. Debe evitar doble reserva y tolerar caída de notificaciones. No elegir microservicios automáticamente.
### Drivers y escenarios de calidad
| Atributo | Fuente y estímulo | Entorno | Respuesta | Medida de aceptación propuesta |
|---|---|---|---|---|
| Rendimiento | Cliente consulta estado | 100 solicitudes/min | API responde | p95≤300ms |
| Disponibilidad | Notificador caído | Operación normal | Reserva queda registrada | 0 reservas perdidas en prueba de 100 |
| Consistencia | Dos operadores reservan vehículo | Concurrencia | Una sola reserva activa | 0 duplicados en 100 intentos simultáneos |
| Seguridad | Usuario sin rol intenta asignar | Operación normal | Rechazar y registrar | 100% intentos no autorizados devuelven 403 |
| Modificabilidad | Cambio de proveedor de mapas | Desarrollo | Sustituir adaptador | Sin modificar dominio ni contrato público |
Son metas, no resultados medidos. Distingue requisito funcional (registrar), restricción (usar .NET 10 si enunciado lo pide), escenario medible (p95) y decisión (caché). En examen no declares un atributo logrado solo por dibujar una base de datos.
### ADD iterativo
Iteración 1: diseño general, seleccionar módulos y contratos. Drivers: consistencia y equipo reducido. Alternativas: monolito modular frente a microservicios desde inicio. Decisión inicial: monolito modular con límites DDD, DB transaccional, adaptador notificación. Consecuencia: despliegue conjunto, simplicidad. Iteración 2: separar notificaciones si hay dependencia externa lenta; cola persistente, reintentos, métricas. Iteración 3 (para logro de microservicios del curso): separar Fleet/Reservations al justificar independencia, dividir datos y orquestar reserva.
ADR completo: título, fecha, estado, contexto, drivers, alternativas, decisión, consecuencias, validación, condición de revisión. Ejemplo ADR-002: comunicación asíncrona para notificaciones; alternativa REST directo; broker evita bloquear reserva, aumenta complejidad y consistencia eventual; validar broker caído, recuperación, duplicados y DLQ. Reabrir si volumen bajo y mantenimiento supera beneficio. ADD no es elegir patrón sin comparar.

## 2. Documentación arquitectónica con C4
### Contexto
```mermaid
flowchart LR
  C[Cliente] -->|Solicita reserva| S[Sistema de transporte]
  O[Operador] -->|Asigna y supervisa| S
  S -->|Envía aviso| N[Proveedor de mensajería]
  S -->|Consulta rutas| M[Proveedor de mapas]
```
No incluir tablas, clases ni contenedores internos aquí.
### Contenedores
```mermaid
flowchart LR
  C[Cliente] --> W[SPA Vue]
  O[Operador] --> W
  W -->|HTTPS| G[Gateway]
  G --> R[Reservations API]
  G --> F[Fleet API]
  R --> RD[(Reservations DB)]
  F --> FD[(Fleet DB)]
  R --> Q[Broker de eventos]
  Q --> F
  F --> Q
  Q --> N[Notification Worker]
  N --> X[Proveedor externo]
```
Para entrega formal agrega límites, tecnologías, responsabilidad y protocolo de cada relación. C4 container es unidad ejecutable o almacén, no sinónimo de Docker.
### Componentes dentro de Reservations API
```mermaid
flowchart TD
  H[REST Controller] --> U[Reserve Use Case]
  U --> D[Reservation Aggregate]
  U --> P[Reservation Repository Port]
  U --> B[Outbox Port]
  A[EF Adapter] -. implements .-> P
  E[Outbox Adapter] -. implements .-> B
  A --> DB[(Reservations DB)]
  E --> DB
```
Despliegue: navegador → TLS ingress → réplicas API → red privada DB/broker; worker independiente. Señala zonas, instancias, red, secretos, observabilidad. Dinámico: secuencia concreta de llamada. No confundir diagrama de componentes con uno de clases.

## 3. DDD estratégico y táctico
| Contexto | Responsabilidad | Aggregate | Invariante |
|---|---|---|---|
| Reservations | Solicitud y estado | Reservation | No confirmar sin reserva de vehículo |
| Fleet | Capacidad y disponibilidad | VehicleSchedule | No solapar reservas activas |
| Notifications | Entrega de avisos | Notification | No duplicar aviso por evento |
| IAM | Identidad y permisos | User | Solo rol operador asigna |
Lenguaje ubicuo: solicitud, reserva, asignación y cancelación no son sinónimos. IDs referencian entidades externas, no compartir clases de dominio entre servicios. Context map: Reservations consume Fleet mediante contrato publicado; ACL (anticorruption layer, distinto de access control list de Redes) traduce respuesta a modelo local. Value object TimeRange exige inicio<fin; igualdad por valores. Aggregate protege invariante y controla cambios, no colección arbitraria de entidades.
Ejercicio: una reserva contiene paradas y ventana horaria. ¿Parada entidad o value object? Si se edita y rastrea por identidad, entidad; si solo representa ubicación/orden por valor y se reemplaza completa, VO. Justifica con requisito.
Caso de uso hexagonal:
```python
from dataclasses import dataclass
@dataclass(frozen=True)
class Window:
    start:int
    end:int
    def __post_init__(self):
        if self.end<=self.start:raise ValueError("ventana inválida")
    def overlaps(self,other):
        return self.start<other.end and other.start<self.end
class Reserve:
    def __init__(self,repo): self.repo=repo
    def execute(self,vehicle,window):
        if any(w.overlaps(window) for w in self.repo.windows(vehicle)):
            raise ValueError("ocupado")
        self.repo.add(vehicle,window)
class MemoryRepo:
    def __init__(self):self.data={}
    def windows(self,v):return self.data.get(v,[])
    def add(self,v,w):self.data.setdefault(v,[]).append(w)
r=MemoryRepo();u=Reserve(r);u.execute(1,Window(10,12))
assert not Window(10,12).overlaps(Window(12,14))
```
Modelo para explicar dependencia hacia puerto, no implementación productiva: falta transacción y control concurrencia en repo. En BD, evita carrera check-then-insert mediante bloqueo/constraint apropiado y reintento controlado. Dos intervalos contiguos no solapan si [inicio,fin).

## 4. Microservicios y consistencia distribuida
Comparación: monolito simple para equipo reducido, modular si se desea desacoplar; microservicios para despliegue y escala independientes con capacidad operativa; event-driven si procesamiento diferido tolerable. Patrón Strangler: poner fachada, extraer capacidad, migrar datos y tráfico, retirar antiguo flujo. No hacer dual write ingenuo a DB y broker.
### Saga con fallos
Estados Reservations: Pending→VehicleReserved→Confirmed; si falla, Cancelling→Cancelled; si compensación falla, RequiresAttention. Eventos con IDs y versión. Flujo:
1 POST /reservations devuelve 202 y Location, registra Pending + Outbox en misma transacción.
2 Worker publica ReservationRequested.
3 Fleet procesa con Inbox único por eventId; verifica disponibilidad de forma atómica; emite VehicleReserved o VehicleRejected.
4 Reservations procesa resultado idempotentemente, confirma o cancela.
5 Notifier recibe ReservationConfirmed; si falla, reintenta sin deshacer reserva ya válida.
Si fallo tras reservar pero antes de confirmar, la orquestación envía ReleaseVehicle idempotente. Si estado terminal ya confirmado, no aceptar evento tardío que lo revierta sin una transición de negocio explícita. Ack broker después de persistir. CorrelationId vincula todo el proceso.
```mermaid
sequenceDiagram
  participant R as Reservations
  participant F as Fleet
  participant N as Notifier
  R->>F: ReservationRequested (eventId)
  alt disponible
    F-->>R: VehicleReserved
    R->>R: Confirmar transacción local
    R-->>N: ReservationConfirmed
  else ocupado
    F-->>R: VehicleRejected
    R->>R: Cancelar
  end
```
Prueba de escenarios: éxito, vehículo no disponible, mensaje repetido, worker caído, timeout, mensaje fuera de orden, compensación fallida. Cada caso define estado esperado en ambos servicios, no solo código HTTP.
### Event Sourcing y CQRS
Stream de Reservation: Created(v1), VehicleAssigned(v2), Confirmed(v3). Proyección status=Confirmed; reconstruir desde v1…v3. ExpectedVersion=2 evita escribir sobre evento posterior. Snapshot optimiza replay, no fuente autoritativa independiente. CQRS puede implementarse sin ES (tablas de escritura/lectura o incluso misma DB). No tratar el broker como event store sin garantías de persistencia, consulta y orden.
Consultas cruzadas: API Composition (gateway llama servicios y combina, riesgo latencia/fallos) vs proyección materializada por eventos (rápida, eventual). Ejercicio: lista de reservas con nombre de conductor: proyección con ID y nombre actualizado, mostrar timestamp si relevante; para disponibilidad definitiva consultar Fleet. No confiar en proyección desactualizada para reservar.

## 5. Laboratorio RabbitMQ y resiliencia
Usa entorno local con Docker y versión fijada por disponibilidad. Ejemplo docker run --rm --name broker-lab -p 127.0.0.1:5672:5672 -p 127.0.0.1:15672:15672 rabbitmq:4-management. Credenciales guest solo local de laboratorio, no publicar broker. Consola http://localhost:15672. Crea exchange topic logistics.events, cola fleet.reservations durable, binding reservation.requested. Publica JSON ficticio con eventId, reservationId, vehicleId, version. Consume primero de forma manual en consola; después usa biblioteca oficial. Configura DLQ y retries acotados, no bucle infinito requeue.
Experimento: publica dos mensajes idénticos con mismo eventId; consumidor debería escribir una sola reserva. Simula caída después de persistir y antes de ack: redelivery no duplica efecto si Inbox y cambio están en transacción local. Publicación desde Outbox puede duplicarse si cae antes de marcar enviado; el consumidor idempotente sigue siendo necesario.
Retry vs Circuit Breaker: retry sirve a fallo transitorio; breaker abre cuando falla dependencia repetidamente, bloquea intentos durante intervalo y prueba luego. Bulkhead aísla recursos; timeout acota espera. No ocultar errores, definir métricas de retries, cola, DLQ y estado circuito.
ActiveMQ: estudia colas/topics, protocolos y compatibilidad; no asumir que exchange/binding RabbitMQ existe con la misma API en ActiveMQ.

## 6. Cloud, IaC, despliegue y calidad
Diseña tres entornos: local (Compose), staging (servicios de prueba), producción (no desplegar sin permiso y presupuesto). AWS/Azure/GCP: compara servicio de contenedor, DB gestionada, broker, secretos, monitorización. No mezclar proveedores por obligación. Para multi-cloud, justificar latencia, conectividad, datos, IAM y coste.
IaC de práctica local: Terraform con provider Docker compatible, declara red y contenedor de prueba; terraform init, fmt, validate, plan; aplica solo al entorno propio. State protegido, lock, revisión de plan y destroy solo de recursos de prueba. En cloud, define red, acceso mínimo, DB privada, secreto gestionado, backups, métricas, etiquetas de coste; no incluir claves ni datos reales en código.
Pipeline: lint→unit→integration→build image→scan→deploy staging→smoke→aprobación→deploy prod. Rolling permite actualización gradual; canary envía fracción pequeña y compara métricas; blue/green mantiene dos entornos y cambia tráfico. Migración expand-contract para compatibilidad entre versiones. Readiness decide recibir tráfico; liveness reinicia procesos colgados; startup protege arranque lento.
SLO de ejemplo 99.9% disponibilidad mensual de 30 días: presupuesto de error 43.2 min si métrica basada en tiempo. Diferencia SLI (medición), SLO (objetivo), SLA (acuerdo). RTO 30min y RPO 5min son objetivos de recuperación, probar restauración. Carga: p95 es valor bajo el cual cae 95% de muestras, no media. Prueba 1000 solicitudes, registra percentiles y errores; no afirmar 300ms sin medir.
Serverless: función disparada por evento Confirmed envía aviso, persiste idempotencia, maneja reintentos, timeout y cola muerta. No encadenar llamadas síncronas largas; usar workflow/colas cuando procede. Contrasta función vs worker persistente por latencia, volumen, coste, límites y operación.

## 7. Simulacros detallados y entregables
PC1 (90 min): requisitos clínica, dibuja contexto/contenedores, escribe 3 escenarios de calidad y ADR. Respuesta modelo: equipo pequeño → modular; autenticación y datos separados por módulo; prueba de carga y autorización; justifica si se exige microservicios.
EA1 (120 min): marketplace con Orders/Inventory/Payments. Dibuja contexto y contenedores, context map, Saga con compensación, outbox/inbox y secuencia de fallo. Pregunta: ¿qué hacer si pago confirmado pero mensaje duplicado? Clave idempotente, estado persistente, no doble cargo, reconciliación.
PC2 (90 min): fábrica local integra nube. Proponer adaptador, canal seguro, broker, IaC, métricas, contingencia. Justificar no exponer DB y no reintentar sin límite. EB1 (120 min): integra todo y añade función serverless; documenta tradeoffs, estrategia de despliegue y prueba.
Rúbrica de práctica 20: drivers/ADD 4, C4/DDD 4, coherencia patrones 4, seguridad/cloud 4, validación y sustento 4. TB1: informe con escenarios, ADR, diagramas y prototipo. TB2: implementación acumulada, pruebas verificables, despliegue y reporte de límites. DD1: confirmar formato; guarda evidencia individual. No se ejecutó Docker, Terraform ni microservicios en este turno; los laboratorios son guías, no evidencias de funcionamiento.
