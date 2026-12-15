# Laboratorio de arquitectura: Saga y mensajería

Desde esta carpeta ejecuta python -m unittest -v. Cinco pruebas de una copia idéntica pasaron localmente el 15/12/2026. Se simulan solicitudes, conflicto de vehículo, duplicación y procesamiento diferido; no son microservicios desplegados ni pruebas de concurrencia real. El Outbox/Inbox son colecciones en memoria; perder proceso pierde datos. No se implementa aún compensación tras pago, DLQ ni broker conectado al código.

## Laboratorio RabbitMQ independiente
Docker Compose up -d (requiere Docker instalado, comando no ejecutado aquí). Abre localhost:15672; guest/guest solo para laboratorio local. Crea exchange topic logistics.events, cola durable fleet.reservations, binding reservation.requested; publica {"eventId":"r1:request","reservationId":"r1","vehicleId":7}. Consume desde consola; repite mismo evento y compara con simulación. Para cliente remoto crea usuario/contraseña de laboratorio mediante gestión segura; no publicar puertos fuera de localhost. Finaliza docker compose down; down -v elimina datos del volumen deliberadamente. No es despliegue productivo.

## Del modelo a microservicios
Separar Reservations/Fleet/Notifications en procesos y bases distintas; persistir cambio+outbox por transacción; procesar inbox y cambio en transacción; ack después; idempotencia y estado de Saga, retry/DLQ, compensación, correlación y métricas. Contratos y pruebas en CASO.md. No afirmar que ejecutar saga.py equivale a desplegar arquitectura distribuida. Consulta EJERCICIOS.md y SOLUCIONES.md.
