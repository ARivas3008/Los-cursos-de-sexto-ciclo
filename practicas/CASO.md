# Caso integrador: transporte
## Drivers
100 consultas/min, p95≤300ms (objetivo no medido); una reserva activa por vehículo, cero duplicados en prueba de concurrencia; si notificador cae, registrar reserva y entregar aviso al recuperar. Equipo 5. Presupuesto limitado. Diseño inicial modular, objetivo académico microservicios.
## Contexto y contenedores
```mermaid
flowchart LR
  C[Cliente] --> UI[Frontend]
  O[Operador] --> UI
  UI --> G[Gateway]
  G --> R[Reservations]
  G --> F[Fleet]
  R --> RD[(Reserva DB)]
  F --> FD[(Flota DB)]
  R --> Q[Broker]
  Q --> F
  F --> Q
  Q --> R
  Q --> N[Notifications]
  N --> ND[(Avisos DB)]
```
## Contratos
POST /reservations: 202 y Location; GET /reservations/{id}: estado. ReservationRequested eventId, reservationId, vehicleId, version; Fleet emite VehicleReserved o VehicleRejected; Reservations emite ReservationConfirmed; Notification consume. Eventos no contienen secretos. Regla de propietario/rol en backend.
## ADR-001
Alternativas REST síncrono vs mensajería. Elegir mensajes para tolerar dependencia caída; aceptar consistencia eventual, idempotencia y operación adicional. Validar caída de worker, duplicados, conflicto, tiempo de recuperación. No asumir que RabbitMQ garantiza exactamente una entrega.
## Evidencia
| Caso | Esperado | Observado |
|---|---|---|
| Solicitud única | Confirmed y aviso | Prueba en memoria |
| Dos solicitudes mismo vehículo | una confirmada, otra cancelada | Prueba en memoria |
| Evento repetido | un efecto | Prueba en memoria |
| Worker detenido | Pending hasta procesar | Simulación en memoria |
| Reinicio con DB y broker | recuperar estado | Pendiente real |
| Concurrencia 100 peticiones | sin doble reserva | Pendiente real |
| p95≤300ms | medición bajo carga | Pendiente real |
