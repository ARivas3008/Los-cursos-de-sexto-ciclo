# Guía de preparación — Aplicaciones Web

> **Práctica:** [Laboratorios, ejercicios y soluciones](practicas/README.md).

> **Continuación:** [Manual ampliado, ejercicios y laboratorios adicionales](MANUAL-AMPLIADO.md).

Base: [SILABO.md](SILABO.md), UPC 2026-2. Los ejercicios y proyectos son originales de práctica; la distribución semanal dentro de las unidades es propuesta, no cronograma oficial. Objetivo: implementar de cero una solución frontend/backend, explicar cada decisión y probarla sin asistencia durante simulacros.

## Ruta y recursos reales

- Learning Center UPC 2025-2: https://github.com/upc-pre-202520-1asi0730-7469/learning-center (README y package.json consultados: Vue 3, PrimeVue, Pinia, Router, i18n, Axios, Vite y json-server).
- Learning Center Vue de Eslander-Celis: https://github.com/Eslander-Celis/learning-center-vue (consultados README, package.json, src/main.js, src/router.js, src/publishing/domain/model/category.entity.js, src/publishing/application/publishing.store.js, src/publishing/infrastructure/publishing-api.js y server/db.json). Publishing e IAM, aunque IAM está deshabilitado en el router del ejemplo. No confundir mock API con backend seguro.
- Vue: https://vuejs.org/guide/essentials/reactivity-fundamentals y https://vuejs.org/guide/essentials/forms
- Documentación complementaria: https://primevue.org/ ; https://pinia.vuejs.org/ ; https://router.vuejs.org/ ; https://vue-i18n.intlify.dev/ ; https://learn.microsoft.com/aspnet/core/ ; https://learn.microsoft.com/ef/core/ ; https://scalar.com/ ; https://learn.microsoft.com/dotnet/ai/
- Para el backend se adopta la convención de las prácticas previas: .NET 10, C# 14, Scalar, DDD, CQRS y EF Core; proveedor MySQL compatible si el enunciado lo requiere. No son todas exigencias expresas del sílabo.

## Parte 1 — Semanas 1–2: fundamentos C# y REST

HTTP comunica clientes y servidores: GET consulta, POST crea, PUT sustituye, PATCH modifica parcialmente, DELETE elimina. 200 éxito, 201 creado, 204 sin cuerpo, 400 entrada inválida, 401 no autenticado, 403 sin permiso, 404 ausente, 409 conflicto, 500 fallo inesperado. REST identifica recursos con URI, usa representaciones JSON y no guarda estado de sesión del cliente en el servidor. Richardson: nivel 0 RPC sobre HTTP; 1 recursos; 2 verbos/códigos; 3 enlaces hipermedia. JSON no convierte por sí solo un servicio en REST.

C# combina clases, interfaces, encapsulación y polimorfismo. Un record sirve para valores/DTO; una entidad conserva identidad. LINQ permite filtrar, proyectar y ordenar; async/await evita bloquear el hilo durante E/S, no hace mágicamente más rápida una tarea CPU. Nullable indica ausencia posible.

```csharp
public record CreateCourse(string Title, int CategoryId);
public sealed class Course {
    public int Id { get; private set; }
    public string Title { get; private set; } = "";
    public int CategoryId { get; private set; }
    private Course() {}
    public Course(string title, int categoryId) {
        if (string.IsNullOrWhiteSpace(title) || categoryId <= 0)
            throw new ArgumentException("Datos inválidos");
        Title = title.Trim(); CategoryId = categoryId;
    }
}
```

Laboratorio: instalar SDK .NET 10, verificar dotnet --info; crear solución y API con dotnet new webapi -n Academy.Api -f net10.0 --use-controllers; dotnet run --project Academy.Api. Inspeccionar Program.cs, controlador, DI y OpenAPI. Crear GET /api/v1/courses en memoria y probar con curl. Usar los nombres EXACTOS del enunciado real.

Ejercicio: una biblioteca permite consultar libros por categoría y registrar un préstamo. Diseñar URI y códigos. Solución: GET /api/v1/books?categoryId=2; POST /api/v1/loans; 201 con Location si existe el recurso, 409 si no está disponible; 404 si no existe libro. Evitar GET /createLoan.

## Parte 2 — Semanas 3–8: frontend Vue 3 (PC1 y EA1)

### 2.1 Arranque y JavaScript
Instala Node compatible con la versión del Vite elegido. npm create vue@latest, selecciona Router y Pinia, npm install, npm run dev. Para reproducir un repositorio usa su lockfile y npm ci si existe. Instala PrimeVue, @primeuix/themes, primeicons, primeflex, axios y vue-i18n según versiones compatibles. Revisa src/main.js del Learning Center: registra plugins y tema Material antes de mount. Las variables VITE_* son públicas en el navegador, nunca secretos.

JavaScript: let/const, objetos, destructuring, módulos import/export, map/filter/find, promesas y try/catch. Ejemplo: courses.filter(c => c.categoryId === 2).map(c => c.title). Resultado: títulos de la categoría 2. Usa ===; convierte explícitamente los IDs cuando la ruta entrega strings. No mutar props.

### 2.2 Reactividad y componentes
ref conserva un valor reactivo (en JS se usa .value); reactive envuelve objetos; computed deriva valores sin duplicar estado; watch reacciona a cambios con efectos. Props entran, emits salen; v-for requiere key estable; v-if decide montaje y v-show cambia visibilidad.

```vue
<script setup>
import { ref, computed } from 'vue'
const courses = ref([{id:1,title:'Vue'},{id:2,title:'C#'}])
const search = ref('')
const filtered = computed(() => courses.value.filter(c =>
  c.title.toLowerCase().includes(search.value.toLowerCase())))
</script>
<template>
  <label for="search">Buscar</label>
  <input id="search" v-model="search" />
  <p v-if="!filtered.length">Sin resultados</p>
  <ul><li v-for="c in filtered" :key="c.id">{{c.title}}</li></ul>
</template>
```

Prueba buscar vue, C#, vacío y texto inexistente. En PrimeVue reemplaza los controles con InputText, DataTable, Column y Button, manteniendo labels, foco y teclado. No sacrificar accesibilidad por diseño.

### 2.3 DDD inspirado en Learning Center
Estructura propuesta (ajustar nombres a referencia/enunciado):
```text
src/
  publishing/
    domain/model/course.entity.js
    application/publishing.store.js
    infrastructure/course.assembler.js
    infrastructure/publishing-api.js
    presentation/views/course-list.vue
    presentation/publishing-routes.js
  shared/infrastructure/base-api.js
  shared/infrastructure/base-endpoint.js
  shared/presentation/
  iam/
  main.js
  router.js
  i18n.js
server/db.json
```
Domain representa conceptos; Application coordina casos de uso y estado; Infrastructure realiza HTTP y adapta recursos; Presentation presenta y llama al store. El LC consultado usa Category/Tutorial, no Course en esa variante. El siguiente ejemplo adapta a cursos. Un assembler separa el contrato externo de la entidad: toEntity(r) => new Course({id:r.id,title:r.title,categoryId:r.categoryId}). No hacer HTTP desde la entidad.

```js
// infrastructure/course-api.js
import axios from 'axios'
const api = axios.create({baseURL:import.meta.env.VITE_API_URL})
export const courseApi = {
  list: () => api.get('/courses'),
  create: data => api.post('/courses', data),
  update: (id,data) => api.put('/courses/'+id,data),
  remove: id => api.delete('/courses/'+id)
}
```
```js
// application/courses.store.js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { courseApi } from '../infrastructure/course-api.js'
export const useCourses = defineStore('courses', () => {
  const items = ref([]), loading = ref(false), error = ref(null)
  const count = computed(()=>items.value.length)
  async function load() {
    loading.value=true; error.value=null
    try { items.value=(await courseApi.list()).data }
    catch(e){ error.value='No se pudieron cargar cursos' }
    finally { loading.value=false }
  }
  async function add(data) {
    const res = await courseApi.create(data)
    items.value.push(res.data)
  }
  return {items,loading,error,count,load,add}
})
```
En una versión DDD más completa, usa assembler para mapear respuesta, captura errores de escritura, separa resource de entity y controla loading en cada operación. Evita el error de evaluar un objeto ref como booleano en JavaScript: usa categoriesLoaded.value.

### 2.4 Laboratorio CRUD, relaciones y formularios
Crea server/db.json con categories [{id:1,name:"Web"}] y courses [{id:1,title:"Vue",categoryId:1}]. Usa json-server compatible; para la referencia 0.17.4: npx json-server@0.17.4 --watch server/db.json --port 3000. .env.development: VITE_API_URL=http://localhost:3000. Si sigues el LC de Eslander revisa su script y routes.json (prefijo /api/v1). No mezcles ambos contratos.

Formulario: título obligatorio no vacío, longitud máxima, categoría existente. v-model.trim, @submit.prevent, mensaje específico y botón deshabilitado durante envío. Validar también en backend. Para relaciones, carga categorías y muestra category.name asociado por ID; no supongas que el API devuelve objeto anidado. Prueba fallo de red, IDs inválidos, error 409 y lista vacía. Router: /courses, /courses/:id y fallback; guarda rutas privadas con beforeEach, pero el backend debe autorizar cada solicitud.

i18n: define messages {es:{courses:'Cursos'},en:{courses:'Courses'}} y createI18n({legacy:false,locale:'es',messages}); usa $t('courses'), no cadenas fijas. Accesibilidad: HTML semántico, label asociado, aria-live para errores, contraste, navegación teclado, idioma del documento. npm run build produce dist; para history mode configura fallback SPA en hosting. En GitHub Pages configura base de Vite y usa hash history o una estrategia de fallback.

### 2.5 Simulacros PC1 y EA1 (no exámenes oficiales)
PC1 90 min: catálogo de eventos con título, fecha y tipo. Mostrar tarjetas, filtro, formulario validado, estados loading/error. Solución esperada: entidad Event, API, store, vista y componentes; computed filtra, emits informa guardar, no duplicar estado.
EA1 120 min: API mock con departments y employees. CRUD employees, relación por departmentId, ruta detalle, idiomas es/en, accesibilidad y build. Rúbrica propia 20: requisitos 8, capas 4, UI 3, validación/errores 3, i18n/accesibilidad 2. Repetir desde carpeta vacía sin mirar solución.

## Parte 3 — Semanas 9–12: backend ASP.NET Core (PC2)

### 3.1 Capas y flujo
Bounded context Publishing; Domain/Model/Aggregates, Commands y Queries; Application/Internal/CommandServices y QueryServices; Infrastructure/Persistence/EFCore/Repositories; Interfaces/REST/Resources, Transform y Controllers. Shared para UnitOfWork y BaseRepository si corresponde. Domain no depende de ASP.NET. Controller transforma resource a command; handler verifica regla, repositorio persiste, UnitOfWork confirma; assembler devuelve DTO.

### 3.2 EF Core y modelo
Instala versiones compatibles de Microsoft.EntityFrameworkCore, proveedor y herramientas EF. Para práctica local se puede elegir SQLite; para examen usa MySQL si se indica. DbContext representa unidad de trabajo; DbSet consulta entidades. Data Annotations como [Required] y Fluent API configuran persistencia; reglas de negocio también en dominio.
```csharp
protected override void OnModelCreating(ModelBuilder m) {
    m.Entity<Course>().HasKey(x => x.Id);
    m.Entity<Course>().Property(x => x.Title).IsRequired().HasMaxLength(100);
    m.Entity<Course>().HasIndex(x=>new{x.CategoryId,x.Title}).IsUnique();
    m.Entity<Course>().HasOne<Category>().WithMany()
      .HasForeignKey(x=>x.CategoryId).OnDelete(DeleteBehavior.Restrict);
}
```
Requiere clases Course y Category, DbContext y using Microsoft.EntityFrameworkCore. Configura conexión mediante User Secrets o entorno. dotnet ef migrations add InitialCreate; dotnet ef database update. No aplicar migrations destructivas a BD real sin revisión. LINQ: AsNoTracking para lecturas, Where y Select antes de ToListAsync; Include solo cuando necesitas navegación. Evita N+1. SaveChanges es transaccional cuando el proveedor lo admite; usa BeginTransactionAsync para varias operaciones atómicas locales.

### 3.3 REST, CQRS, pruebas
Ejemplo de flujo POST /api/v1/courses: DTO CreateCourseResource; valida Title y CategoryId; comprueba categoría y duplicado; crea Course, guarda y retorna CreatedAtAction(nameof(GetById), new {id=course.Id}, resource). GET lista y por ID; PUT 204 o recurso actualizado según contrato; DELETE 204; 404 si no existe, 409 por conflicto. Usa ProblemDetails para error legible, no exponer stack trace. Inyecta servicios por constructor y registra AddScoped. OpenAPI: AddOpenApi/MapOpenApi y Scalar.AspNetCore con MapScalarApiReference en entorno adecuado. Documenta response codes y ejemplos.

Simulacro PC2 120 min: pedidos con cliente, fecha y estado; POST valida existencia, GET por cliente, PUT cambia estado solo si transición válida. Solución: Order aggregate, CreateOrderCommand, query por CustomerId, repository, service y controller; prueba 201, 400, 404, 409. Evita editar Id desde cliente. Rúbrica propia: endpoint 6, dominio/DDD 5, persistencia 4, errores 3, build 2.
Comprobaciones: dotnet restore; dotnet build; dotnet test; ejecutar y probar con Scalar/curl. Usa base de datos de prueba y datos ficticios.

## Parte 4 — Semanas 13–16: seguridad, IA y proyecto final

Autenticación identifica; autorización decide. Hash de contraseña con algoritmo adecuado (p. ej. ASP.NET Identity/BCrypt), JWT con firma, expiración, issuer y audience validados, HTTPS, roles y políticas, CORS restringido. No guardar contraseñas, tokens o API keys en Git. Mitiga XSS escapando texto (no v-html con datos no confiables), CSRF si cookies, inyección mediante parámetros/EF, IDOR verificando acceso al recurso. No confiar en un guard de Vue como control único. Para i18n backend, recursos y cultura de solicitud.

IA: Microsoft.Extensions.AI abstrae clientes de chat/embeddings; registra un IChatClient con proveedor configurado en servidor, limita tamaño, coste y tiempo; nunca aceptar respuesta de IA como autorización. Caso: generar una sugerencia de resumen de tutorial, mostrarla editable, no persistir sin confirmación. Prueba timeout y contenido inválido usando un mock. No usar IA en simulacros individuales para medir preparación.

Proyecto transversal: Learning Academy propia con Publishing (categorías/cursos) e IAM (usuarios/roles); frontend Vue, backend .NET, DB, documentación, despliegue y pruebas. Hito TB1 semana 7: problema, historias, bounded contexts, diseño y frontend conectado a mock; TB2 semana 15: backend real, seguridad, despliegue, evidencias y video. 30% de TB2 es responsabilidad social según sílabo: tutoriales HTML/CSS para escolares; referencia consultada https://github.com/AGROFLET/webdev-course-nexaweb (no reutilizar links de ejemplo sin verificar). DD1: confirmar formato con docente. EB1: practicar caso nuevo con restricciones, no memorizar la estructura.

Checklist de dominio: [ ] crear frontend sin plantilla copiada; [ ] CRUD y relaciones; [ ] i18n y accesibilidad; [ ] API DDD desde cero; [ ] EF y transacciones; [ ] HTTP y errores; [ ] seguridad y despliegue; [ ] integración IA segura; [ ] explicar cada archivo; [ ] dos simulacros con 17/20 o más. Los fragmentos son didácticos, no se ejecutaron aquí; valida con versiones y entorno de tu curso.
