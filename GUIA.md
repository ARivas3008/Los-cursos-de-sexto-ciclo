# Guía de preparación — Fundamentos de Arquitectura de Software

> **Práctica:** [Laboratorios, ejercicios y soluciones](practicas/README.md).

> **Continuación:** [Manual ampliado, ejercicios y laboratorios adicionales](MANUAL-AMPLIADO.md).

Base: [SILABO.md](SILABO.md), UPC 2026-2. Guía de práctica original; los entregables y rúbricas propuestas no son oficiales. Recursos: [C4 Model](https://c4model.com/), [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/patterns), [Saga](https://learn.microsoft.com/azure/architecture/patterns/saga), [Event Sourcing](https://learn.microsoft.com/azure/architecture/patterns/event-sourcing), [microservices patterns](https://learn.microsoft.com/en-us/azure/architecture/microservices/design/patterns), [RabbitMQ tutorials](https://www.rabbitmq.com/tutorials), [Terraform](https://developer.hashicorp.com/terraform/docs), [Docker](https://docs.docker.com/). Objetivo: resolver un caso, diseñar y justificar, luego implementar y validar.

## Parte 1 — Semanas 1–2: arquitectura, C4, DDD, ADD

Arquitectura: decisiones estructurales significativas que afectan requisitos, costes y evolución. Diferencia entre funcional (registrar pedido) y atributo de calidad (95% de consultas en menos de 300 ms bajo 100 solicitudes/s). Arquitectura no es solo un diagrama de clases ni una tecnología. Estilos: capas, cliente-servidor, monolito modular, microservicios, event-driven, hexagonal. Elegir según restricciones, no popularidad.

### 1.1 Modelo C4
- Contexto: sistema, personas y sistemas externos, relaciones con propósito.
- Contenedores: unidades ejecutables o almacenes (frontend, API, DB, broker); C4 container no significa necesariamente Docker.
- Componentes: responsabilidades dentro de un contenedor.
- Código: clases/interfaces cuando aporte valor. Complementa con diagramas dinámicos y de despliegue.
Ejemplo para transporte agrícola:
```mermaid
flowchart LR
    U[Operador] -->|Gestiona envíos| S[Plataforma logística]
    T[Transportista] -->|Actualiza estado| S
    S -->|Solicita ruta| M[Servicio de mapas]
```
Diagrama de contenedores:
```mermaid
flowchart LR
    U[Usuario] --> V[Frontend Vue]
    V -->|HTTPS JSON| G[API Gateway]
    G --> A[Shipments API]
    G --> B[Fleet API]
    A --> DA[(Shipments DB)]
    B --> DB[(Fleet DB)]
    A --> Q[Broker]
    Q --> B
```
Cada flecha indica interacción concreta; agrega tecnologías y protocolos, límites y leyenda. No mezclar actores, clases y bases de datos en contexto.

### 1.2 Domain-Driven Design
Dominio es problema de negocio. Subdominios core, supporting, generic; bounded context delimita significado y modelo. Lenguaje ubicuo común con stakeholders. Entidad tiene identidad; value object igualdad por valor e idealmente inmutable; aggregate es frontera de consistencia transaccional; raíz controla invariantes. Repository recupera/persiste aggregates; domain service comportamiento sin dueño natural; domain event expresa hecho pasado. Context map: upstream/downstream, customer-supplier, anticorruption layer para traducir modelos. Un bounded context no implica obligatoriamente un microservicio; empezar con módulo y dividir según necesidades.
Ejercicio: Shipment, Fleet, IAM. Shipment usa VehicleId, no carga entidad Vehicle de otra BD. Regla: no entregar envío antes de despacho. Fleet posee disponibilidad de vehículo; eventos ShipmentAssigned / VehicleReserved. Identifica qué datos pueden quedar temporalmente desactualizados.

### 1.3 ADD (Attribute-Driven Design)
1. Recoger drivers: objetivos, requisitos, restricciones, escenarios de calidad.
2. Elegir elemento a diseñar y objetivo de iteración.
3. Elegir patrones, tácticas y tecnologías candidatas; evaluar tradeoffs.
4. Instanciar elementos, distribuir responsabilidades, definir interfaces.
5. Esbozar vistas y registrar ADR; comprobar contra drivers, repetir.
Escenario de calidad: fuente del estímulo, estímulo, entorno, artefacto, respuesta, medida. Ejemplo: 100 usuarios consultan tracking simultáneamente en hora pico; API devuelve estado, p95<300ms; medir con prueba de carga. Otro: broker caído, API registra pedido y outbox y no pierde evento; entrega al recuperar, en menos de 2 min para escenario de prueba. No declarar medida lograda sin evidencia.
ADR ejemplo: «Elegir comunicación asíncrona para reservas». Contexto: desacoplar picos y tolerar caída Fleet. Alternativas REST síncrono vs broker. Decisión broker con outbox, consumidores idempotentes. Consecuencias: consistencia eventual, latencia, duplicados, observabilidad. Validación: apagar consumer, registrar mensajes, reiniciar, comprobar estado y duplicados.
Herramientas mencionadas en sílabo: Eraser.io, IA, GitLab Duo/Agent Platform, Datadog. Puedes usar Mermaid para practicar; no sustituye requisitos específicos. IA puede ayudar a detectar alternativas, pero verifica medidas y justificaciones.

## Parte 2 — Semanas 3–8: arquitectura empresarial y microservicios

### 2.1 Monolito y descomposición
Monolito despliega conjunto como unidad; puede ser modular y excelente para equipos pequeños. Microservicios despliegan independientemente, con contratos y autonomía de datos; costes: redes, consistencia, CI/CD, operaciones y pruebas. Separar por capacidad de negocio, no por capa técnica. Strangler Fig: extraer flujo gradualmente mediante fachada, dirigir tráfico, migrar datos, retirar antigua función. No compartir base como integración permanente.
Caso: módulo Fleet cambia con frecuencia y requiere escala independiente. Extraer primero contrato de disponibilidad; separar datos con migración, adaptar consumidores; medir latencia y despliegue. Si escala y equipos no lo justifican, monolito modular puede ser preferible.

### 2.2 Comunicación
REST/gRPC síncrono requiere respuesta inmediata; mensajería asíncrona tolera espera y desacopla. Cola: consumidores compiten; pub/sub: cada suscriptor recibe según suscripción. API Gateway centraliza routing, autenticación transversal y rate limiting, no lógica de dominio. Timeout, retry acotado con backoff/jitter, circuit breaker, bulkhead. No reintentar operaciones no idempotentes sin clave de idempotencia. Correlation ID y trazas para seguir solicitudes; evitar secretos/PII en logs.
Caso: crear pedido retorna 202 si procesamiento pendiente, consulta GET /orders/{id}; no presentar como confirmado antes de reservar.

### 2.3 Saga
Una Saga coordina transacciones locales y compensaciones de negocio. Coreografía: eventos desencadenan pasos; orquestación: coordinador explícito. No es rollback ACID global.
```mermaid
sequenceDiagram
    participant O as Orders
    participant I as Inventory
    participant P as Payments
    O->>I: ReserveStock
    I-->>O: StockReserved
    O->>P: Charge
    alt Pago aceptado
        P-->>O: PaymentAccepted
        O->>O: Confirm
    else Pago rechazado
        P-->>O: PaymentRejected
        O->>I: ReleaseStock
        O->>O: Cancel
    end
```
Outbox: guardar cambio y evento en misma transacción local, publicar después. Inbox/idempotencia: registrar eventId procesado para evitar efecto repetido. Broker suele dar al menos una entrega; ack después de persistir; DLQ para fallos permanentes; versionar contratos. Compensación también puede fallar: reintento, alerta y reparación manual. Ejercicio: pago duplicado → clave estable por pedido y transacción local única. Inventario no debe decrementar dos veces.

### 2.4 Event Sourcing y consultas
Event Sourcing conserva eventos inmutables como fuente de verdad: OrderCreated, ItemAdded, OrderConfirmed. Estado se reconstruye por replay; snapshots aceleran. No equivale a usar broker ni a guardar log de auditoría. Concurrencia optimista por versión del stream, migración de esquema y privacidad son retos. CQRS separa comandos de consultas; no requiere Event Sourcing. Proyección de lectura puede tener retraso.
```python
def state(events):
    s={"status":"NEW","quantity":0}
    for e in events:
        if e["type"]=="ItemAdded":s["quantity"]+=e["quantity"]
        if e["type"]=="Confirmed":s["status"]="CONFIRMED"
    return s
assert state([{"type":"ItemAdded","quantity":2},{"type":"Confirmed"}])=={"status":"CONFIRMED","quantity":2}
```
En producción se validan eventos, versiones y reglas antes de guardar, no dentro de un replay improvisado. Ejercicio: si proyección se cae, reconstruir desde secuencia; garantizar orden por aggregate y procesar duplicados.

### 2.5 Laboratorio y pruebas
Construir dos APIs (Orders, Inventory) independientes con .NET o Spring Boot; endpoints GET health y POST órdenes/reservas, base separada por servicio. Docker Compose local con broker RabbitMQ (imagen/versiones compatibles, credenciales de prueba no públicas), configurar host interno por nombre de servicio. Empieza con REST; luego agrega cola de reserva y confirmación, outbox/inbox y estado pendiente. Contratos JSON con eventId, aggregateId, type, version, timestamp, correlationId. Pruebas unitarias de invariantes; integración con DB/broker; contrato entre servicios; end-to-end; carga y fallos. CI compila y ejecuta tests, crea imagen, escanea y despliega. Estrategias rolling, blue/green, canary según plataforma; readiness/liveness distintas; migraciones compatibles hacia atrás.
TB1 semana 7: C4, ADD, drivers, DDD/context map, ADR, prototipo y pruebas. EA1 semana 8: diseñar caso con C4, descomposición, comunicación, Saga y tradeoffs. PC1 semana 5: foco en drivers y estilos más contenidos vistos. Alcance de examen inferido, no oficial.

## Parte 3 — Semanas 9–13: cloud native, integración, IaC y arquitectura limpia

### 3.1 Cloud
IaaS VM/red, PaaS plataforma gestionada, SaaS aplicación. Cloud native prioriza automatización, contenedores/servicios administrados, escalabilidad y tolerancia a fallos. Distingue escalado vertical/horizontal, disponibilidad vs durabilidad, región/zona, balanceo, caché, autoescalado, almacenamiento y backup. RTO tiempo objetivo de recuperación; RPO pérdida temporal tolerable. Multi-cloud puede reducir dependencia pero agrega costes, identidad, redes, consistencia y operación. No elegir por cantidad de logos.
Ejemplo: frontend estático, API en Cloud Run/Azure Container Apps/ECS según proveedor, BD administrada y broker gestionado; balanceo, TLS, IAM mínimo, secretos gestionados. Valida presupuesto y límites, usa entornos locales primero.

### 3.2 IaC
Infraestructura como código declara recursos reproducibles y versionados. Terraform: init, fmt, validate, plan, apply con revisión, destroy solo en entorno desechable. State puede contener secretos; backend remoto protegido, locking, no commitear tfstate. Variables por entorno y outputs sin secretos. Drift: cambios manuales fuera del código. Laboratorio: configura proveedor y un recurso de prueba sin credenciales embebidas; plan y revisar coste/region; si no hay cuenta usa docker provider o solo plan de laboratorio. No desplegar recursos facturables sin consentimiento.

### 3.3 Integración y brokers
Niveles: presentación, aplicación/servicios, datos (evitar acoplar schemas); enfoques punto a punto, API, mensajes/eventos, integración por procesos. RabbitMQ: producer publica a exchange, binding enruta a queue, consumer procesa y ack. Direct exact routing key, topic patrones, fanout difusión. ActiveMQ: broker que soporta patrones de cola/topic y protocolos según distribución. Comparar requisitos de entrega, orden, reintentos, throughput y ecosistema. Laboratorio RabbitMQ: exchange logistics.events topic; binding shipment.created; cola fleet-reservation; consumidor idempotente, simula error, DLQ, reintento. Mide tiempo y no confundir entrega con procesamiento exitoso.
Cloud/on-premise: conexión segura, VPN/privada donde corresponda, TLS, auth, timeout, monitoreo. No exponer broker/DB directamente a internet.

### 3.4 Hexagonal y Clean Architecture
Hexagonal: núcleo con ports de entrada/salida; adapters HTTP, DB, mensajería; dominio no conoce infraestructura. Clean: entidades y casos de uso internos, interfaces/adapters/frameworks externos; dependencias de código apuntan hacia dentro. Ejemplo IShipmentRepository definido interior, EfShipmentRepository exterior; inyección en composition root. Caso de uso registra envío y retorna ID. Test con fake repository sin DB. No confundir número fijo de carpetas con arquitectura ni imponer microservicios por usar Clean.

PC2 semana 13: practicar caso cloud, diagramas, IaC, broker, arquitectura hexagonal/limpia. TB2 semana 15: integrar implementación con pruebas y despliegue. DD1: comprobar formato con docente, conservar bitácora de aprendizaje y resultados medidos.

## Parte 4 — Semanas 14–16: serverless, síntesis y defensa
Serverless no significa ausencia de servidores: proveedor gestiona infraestructura. FaaS ejecuta funciones activadas por HTTP/eventos; BaaS servicios gestionados. Stateless entre invocaciones, cold start, límites de tiempo/memoria, coste por ejecución, concurrencia y vendor lock-in. Patrones: event-driven, fan-out/fan-in, colas, orquestación de workflows. Función procesa evento de entrega, valida, guarda estado idempotente y publica notificación; nunca guardar estado solo en memoria. AWS Lambda, Azure Functions, Cloud Functions/Cloud Run functions son ejemplos, no obligación de usar los tres.
Proyecto propuesto: migrar un dominio ficticio de transporte de monolito modular a Shipments y Fleet con gateway y broker. Entregar contexto/contenedores/componentes, context map, escenarios de calidad, ADRs, APIs, datos separados, Saga, eventos, tests y despliegue reproducible; documentar deuda y riesgos. Agregar función de notificación y escenario de falla. Evidencia mínima: comandos, commit, pruebas, mediciones p95, recuperación, screenshots reales del entorno propio. No inventar evidencia.

## Parte 5 — Simulacros y dominio
Caso PC1 90 min: clínica con p95<300ms y disponibilidad; especifica dos escenarios medibles, C4 y ADR. Solución orientativa: monolito modular si equipo pequeño; partición de módulos, caché solo con invalidación y medición; justificar.
Caso EA1 120 min: marketplace con inventario y pagos. Diseño: límites Orders/Inventory/Payments; Saga con compensación, outbox, contratos, idempotencia; explicar eventual consistency y fallos.
Caso PC2 90 min: integrar on-premise con cloud: broker/TLS, puertos/adaptadores, IaC, métricas, contingencia. Caso EB1 120 min: combinar lo anterior con serverless; rúbrica propia 20: requisitos/ADD 4, C4/DDD 4, patrones y tradeoffs 4, cloud/seguridad 4, pruebas y sustentación 4.
Checklist: [ ] C4 sin mezclar niveles; [ ] DDD/context map; [ ] ADD/ADR medibles; [ ] justificar monolito vs microservicios; [ ] Saga y Event Sourcing; [ ] broker y pruebas; [ ] IaC y cloud; [ ] hexagonal/Clean; [ ] serverless; [ ] dos casos ≥17/20 sin asistencia. Laboratorios y fragmentos son propuestas no ejecutadas aquí.
