# Proyecto práctico: Booking Center

Aplicación de reservas inspirada en Learning Center: Vue 3 + Pinia + Router, API ASP.NET Core .NET 10 + EF Core SQLite, validación de dominio y documentación Scalar. Ejemplo didáctico, no plantilla oficial ni solución de examen. Para MySQL cambia proveedor y migraciones según enunciado. El laboratorio utiliza mismo instante como conflicto, no intervalos; autenticación y traducciones completas son ampliaciones pendientes.

## Ejecutar
1. Instala .NET SDK 10 y Node 22 compatible con Vite 6. Desde backend: dotnet restore; dotnet run --urls http://localhost:5080. SQLite crea booking.db local con dos salas.
2. Desde frontend: npm install; npm run dev. Abre http://localhost:5173. API: http://localhost:5080/scalar/v1 (según versión del paquete Scalar), OpenAPI /openapi/v1.json.
3. Prueba crear reserva futura, filtrar por sala, eliminar, asistentes excesivos, duplicados, y servidor apagado. Fecha en formulario es local y se transforma a UTC. No publicar directamente a internet: no tiene autenticación.
4. API: dotnet build; frontend: npm run build. Ejecuta las solicitudes de requests.http cambiando fecha si ya pasó. No se dispone del SDK .NET ni dependencias Vue instaladas aquí; compilación y ejecución integral pendientes. Versiones elegidas como base de práctica, no requisitos oficiales.
5. Amplía con edición, rutas de detalle, PrimeVue Material, i18n, arquitectura DDD completa, migraciones EF, IAM, tests de integración y despliegue. No se afirma que este proyecto ya implemente todos estos requisitos.

Lee EJERCICIOS.md antes de SOLUCIONES.md.
