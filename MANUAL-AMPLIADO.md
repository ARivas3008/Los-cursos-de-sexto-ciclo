# Manual ampliado y cuaderno de laboratorio — Aplicaciones Web

Complementa [GUIA.md](GUIA.md), no la reemplaza. Basado en las cuatro unidades del [sílabo](SILABO.md). Los casos son de elaboración propia, no evaluaciones UPC. Enlaces técnicos consultados: [Vue props](https://vuejs.org/guide/components/props), [Vue eventos](https://vuejs.org/guide/components/events), [ASP.NET Core 10 API](https://learn.microsoft.com/en-us/aspnet/core/web-api/?view=aspnetcore-10.0). Referencias Learning Center: [UPC](https://github.com/upc-pre-202520-1asi0730-7469/learning-center), [versión Vue con DDD](https://github.com/Eslander-Celis/learning-center-vue). Usa sus estructuras como patrón, no como solución idéntica para cualquier caso.

## 1. Preparación inicial: del enunciado al código
Antes de abrir el IDE, subraya: nombre obligatorio, tecnologías, entidades, atributos y tipos, reglas, endpoints, relaciones, filtros, formato de respuesta, restricciones de diseño y evidencia. Ejemplo: una empresa gestiona reservas de salas. Room tiene id, name, capacity; Booking tiene id, roomId, attendees, startsAt. No aceptar asistentes superiores a capacidad, ni fechas pasadas, ni reservas simultáneas de la misma sala. Context Booking, no crear microservicios por cada entidad. Contrato:
| Método | Ruta | Regla |
|---|---|---|
| GET | /api/v1/rooms | lista |
| GET | /api/v1/bookings?roomId=1 | filtro |
| POST | /api/v1/bookings | valida referencia, capacidad y hora |
| GET | /api/v1/bookings/{id} | 404 si no existe |
| DELETE | /api/v1/bookings/{id} | 204 o 404 |
No inventes atributos no solicitados. Si faltan duración y fecha de fin, aclara la semántica de simultaneidad: aquí se usa mismo instante como simplificación. En un sistema real comprueba intervalos solapados.

### C# en profundidad
Tipo por valor (int, decimal, DateTimeOffset) frente a referencia (class, string). decimal para importes, DateTimeOffset para instante con offset, DateOnly para fecha sin hora. Nullable int? puede ser null, no significa 0. Interface define contrato, clase implementa comportamiento; constructor protege invariantes. LINQ diferido se ejecuta al materializar. Ejemplo:
```csharp
var rooms = new[] { new { Id=1, Capacity=6 }, new { Id=2, Capacity=15 } };
var available = rooms.Where(r => r.Capacity >= 10).Select(r => r.Id).ToArray();
// [2]
```
Task<T> representa trabajo asincrónico. Usa CancellationToken desde controller hasta EF, evita .Result y async void. Excepción esperada de negocio se convierte en respuesta adecuada; excepción inesperada se registra y retorna 500 genérico.

## 2. Frontend: laboratorio guiado con DDD
### 2.1 Instalación y mapa del Learning Center
npm create vue@latest booking-web; selecciona Router, Pinia; npm install; npm install axios primevue @primeuix/themes primeicons primeflex vue-i18n; npm run dev. Usa versiones compatibles y lockfile; no mezcles Vue Router 4 y 5 sin revisar migración. En Learning Center, revisa src/main.js (plugins), src/router.js (rutas), publishing/domain/model (identidad), publishing/application/publishing.store.js (casos de uso), publishing/infrastructure/publishing-api.js (HTTP), server/db.json (contrato simulado). Replica responsabilidades, no nombres de otro dominio.

Crea server/db.json:
```json
{"rooms":[{"id":1,"name":"Aula A","capacity":6},{"id":2,"name":"Aula B","capacity":15}],"bookings":[{"id":1,"roomId":2,"attendees":10,"startsAt":"2027-04-10T15:00:00Z"}]}
```
Ejecuta npx json-server@0.17.4 --watch server/db.json --port 3000. El mock solo simula persistencia, no invariantes ni autenticación. Para entrenar fechas, usa una fecha futura respecto al momento de práctica. Configura .env.development con VITE_API_URL=http://localhost:3000.

### 2.2 Modelos, API y assembler
```js
// booking/domain/model/booking.entity.js
export class Booking {
  constructor({id=null,roomId,attendees,startsAt}) {
    Object.assign(this,{id,roomId:Number(roomId),attendees:Number(attendees),startsAt})
  }
}
// booking/infrastructure/booking.assembler.js
import { Booking } from '../domain/model/booking.entity.js'
export const toEntity = r => new Booking(r)
export const toResource = b => ({roomId:b.roomId,attendees:b.attendees,startsAt:b.startsAt})
```
```js
// booking/infrastructure/booking-api.js
import axios from 'axios'
const http=axios.create({baseURL:import.meta.env.VITE_API_URL,timeout:5000})
export const bookingApi={
  rooms:()=>http.get('/rooms'),
  list:()=>http.get('/bookings'),
  create:data=>http.post('/bookings',data),
  remove:id=>http.delete('/bookings/'+id)
}
```
### 2.3 Store de aplicación
```js
// booking/application/booking.store.js
import { defineStore } from 'pinia'
import {ref} from 'vue'
import {bookingApi} from '../infrastructure/booking-api.js'
import {toEntity,toResource} from '../infrastructure/booking.assembler.js'
export const useBookingStore=defineStore('booking',()=>{
  const rooms=ref([]), bookings=ref([]), loading=ref(false), error=ref('')
  async function load(){
    loading.value=true;error.value=''
    try{
      const [r,b]=await Promise.all([bookingApi.rooms(),bookingApi.list()])
      rooms.value=r.data;bookings.value=b.data.map(toEntity)
    }catch(e){error.value='No se pudo cargar'}
    finally{loading.value=false}
  }
  async function add(booking){
    const room=rooms.value.find(r=>Number(r.id)===booking.roomId)
    if(!room || !Number.isInteger(booking.attendees) ||
       booking.attendees<1 || booking.attendees>room.capacity)
      throw new Error('Capacidad inválida')
    if(!(Date.parse(booking.startsAt)>Date.now()))throw new Error('Fecha inválida')
    if(bookings.value.some(b=>b.roomId===booking.roomId &&
      Date.parse(b.startsAt)===Date.parse(booking.startsAt)))
      throw new Error('Sala ocupada')
    const {data}=await bookingApi.create(toResource(booking))
    bookings.value.push(toEntity(data))
  }
  async function remove(id){await bookingApi.remove(id);bookings.value=bookings.value.filter(b=>b.id!==id)}
  return {rooms,bookings,loading,error,load,add,remove}
})
```
La validación en store mejora UX, pero el servidor debe repetirla de manera atómica: dos clientes podrían enviar simultáneamente. En el ejemplo no hay control de concurrencia del mock.

### 2.4 Vista, componentes y relación
```vue
<script setup>
import {onMounted,ref,computed} from 'vue'
import {useBookingStore} from '../../application/booking.store.js'
import {Booking} from '../../domain/model/booking.entity.js'
const store=useBookingStore()
const roomId=ref(''), attendees=ref(1), startsAt=ref(''), msg=ref(''), saving=ref(false)
const filter=ref('')
const visible=computed(()=>store.bookings.filter(b=>!filter.value||b.roomId===Number(filter.value)))
onMounted(()=>store.load())
async function submit(){
  saving.value=true;msg.value=''
  try{await store.add(new Booking({roomId:roomId.value,attendees:attendees.value,startsAt:new Date(startsAt.value).toISOString()}));msg.value='Reserva creada'}
  catch(e){msg.value=e.message}
  finally{saving.value=false}
}
</script>
<template>
  <p v-if="store.loading">Cargando...</p><p role="alert" v-if="store.error">{{store.error}}</p>
  <form @submit.prevent="submit">
    <label for="room">Sala</label>
    <select id="room" v-model="roomId" required>
      <option disabled value="">Seleccione</option>
      <option v-for="r in store.rooms" :key="r.id" :value="r.id">{{r.name}}</option>
    </select>
    <label for="att">Asistentes</label><input id="att" type="number" min="1" v-model.number="attendees" required>
    <label for="time">Inicio local</label><input id="time" type="datetime-local" v-model="startsAt" required>
    <button :disabled="saving">Reservar</button>
    <p aria-live="polite">{{msg}}</p>
  </form>
  <label for="filter">Filtrar por ID de sala</label><input id="filter" v-model="filter">
  <ul><li v-for="b in visible" :key="b.id">{{store.rooms.find(r=>Number(r.id)===b.roomId)?.name ?? 'Sala desconocida'}}: {{b.attendees}}</li></ul>
</template>
```
Guarda la vista en booking/presentation/views/booking-list.vue, registra ruta /bookings y un RouterLink. Integra PrimeVue Select, InputNumber, DatePicker, DataTable y Toast tras comprobar su API de versión. Traduce los textos con i18n. Añade acción eliminar con confirmación y estado de carga. Extrae formulario hijo con defineProps para salas y defineEmits para submit: el hijo no debe alterar directamente el array del padre.

## 3. Backend .NET: laboratorio reproducible
dotnet new webapi -n Booking.Api -f net10.0 --use-controllers. Agrega Microsoft.EntityFrameworkCore.Sqlite y Microsoft.EntityFrameworkCore.Design versión 10.x compatible con SDK, Scalar.AspNetCore compatible. Para examen usa proveedor MySQL requerido. Estructura: Booking/Domain, Application, Infrastructure, Interfaces; Shared para contratos comunes. Primero implementa una vertical, luego extrae repositorios. Un modelo simplificado:
```csharp
public sealed class Room {
  public int Id { get; set; }
  public string Name { get; set; } = "";
  public int Capacity { get; set; }
}
public sealed class Booking {
  public int Id { get; private set; }
  public int RoomId { get; private set; }
  public int Attendees { get; private set; }
  public DateTimeOffset StartsAt { get; private set; }
  private Booking() {}
  public Booking(int roomId,int attendees,DateTimeOffset startsAt,int capacity,DateTimeOffset now) {
    if(roomId<=0 || attendees<1 || attendees>capacity || startsAt<=now)
      throw new ArgumentException("Reserva inválida");
    RoomId=roomId; Attendees=attendees; StartsAt=startsAt.ToUniversalTime();
  }
}
```
DbContext expone DbSet<Room> Rooms, DbSet<Booking> Bookings; configura FK Restrict y único (RoomId,StartsAt), título requerido. En SQLite DateTimeOffset tiene limitaciones de consulta/ordenación; para búsquedas por tiempo guarda UTC DateTime o ticks con conversión coherente. Usa migraciones. Program.cs: AddControllers, AddDbContext con UseSqlite("Data Source=booking.db"), AddOpenApi, MapControllers, MapOpenApi y MapScalarApiReference en desarrollo. Configura CORS para origen frontend exacto. No habilites AnyOrigin con credenciales.

Controller POST: recibe record CreateBookingResource(int RoomId,int Attendees,DateTimeOffset StartsAt); llama servicio; busca Room, 404 si no existe; valida dominio, 400 si inválido; comprueba duplicado, 409; agrega a DbSet, SaveChangesAsync(ct); devuelve CreatedAtAction. El índice único protege concurrencia; captura DbUpdateException solo si se confirma violación de unicidad y retorna 409, no ocultes fallos distintos. DTO de salida separado. GET con AsNoTracking y filtro opcional; evita serializar entidades con navegaciones cíclicas. Añade integración con base de prueba.
Pruebas: POST válido 201 y Location; 0 asistentes 400; capacidad excedida 400; sala 999 404; fecha pasada 400; duplicado 409; GET inexistente 404; filtro solo sala solicitada; DELETE 204. Ejecuta dotnet build y dotnet test antes de conectar frontend.

## 4. Simulacros adicionales (resolver sin mirar)
A — PC1, 75 min: catálogo de dispositivos IoT con nombre, tipo, estado. Listar, filtrar por estado, crear con validación, mostrar error al caer mock. Solución: Device entity, API, store, computed y formulario hijo; lista vacía y loading independientes.
B — EA1, 120 min: talleres y docentes, CRUD talleres, relación docenteId, detalle por ruta, es/en, navegación teclado, build. Solución: dos recursos, assembler, store con carga paralela, router params numéricos, formulario de edición precargado, errores persistentes.
C — PC2, 120 min: envíos con tracking único, peso positivo y estado Pending/Dispatched/Delivered. POST y GET filtro, PATCH transición; no permitir Delivered desde Pending. Solución: aggregate con método Dispatch/Deliver, índice único, servicios command/query, controller y ProblemDetails; 409 para transición inválida.
D — EB1, 150 min: inventario y solicitudes de reposición, JWT y roles, API documentada, frontend con filtros, errores y accesibilidad. Agrega resumen IA opcional solo en servidor con validación. Solución: IAM separado, Inventory bounded context, controles de autorización por recurso, DTO, pruebas 401/403, no exponer key.
Rúbrica propia por caso: funcionalidad 8, estructura 4, validaciones 4, pruebas 2, claridad 2. No usar asistencia durante la medición.

## 5. Plan de 16 sesiones de vacaciones
1 HTTP/C#; 2 API en memoria; 3 JS y Vite; 4 componentes; 5 store y API; 6 CRUD; 7 router/i18n; 8 simulacro frontend; 9 modelado backend; 10 EF/migración; 11 CQRS/DTO; 12 validaciones; 13 seguridad; 14 integración/deploy; 15 responsabilidad social y sustentación; 16 simulacro integral. Cada sesión: teoría 30 min, código 90 min, pruebas 30 min, bitácora 15 min. Repite tareas con nombres de dominio diferentes.
Estado: ejemplos escritos y revisados conceptualmente, no compilados ni desplegados aquí. Los fragmentos requieren crear los archivos de infraestructura y configuración descritos; no constituyen todavía un repositorio ejecutable completo.
