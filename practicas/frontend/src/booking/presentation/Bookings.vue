<script setup>
import {ref,computed,onMounted} from 'vue'
import {useBookings} from '../application/store.js'
import {Booking} from '../domain/booking.js'
const store=useBookings()
const room=ref(''),count=ref(1),date=ref(''),filter=ref(''),message=ref(''),busy=ref(false)
const visible=computed(()=>store.items.filter(b=>!filter.value||b.roomId===Number(filter.value)))
onMounted(store.load)
async function submit(){
  busy.value=true;message.value=''
  try{await store.add(new Booking({roomId:room.value,attendees:count.value,startsAt:new Date(date.value).toISOString()}));message.value='Reserva creada'}
  catch(e){message.value=e.response?.data?.detail||e.message}
  finally{busy.value=false}
}
async function remove(id){
  if(!confirm('¿Eliminar reserva?'))return
  busy.value=true
  try{await store.remove(id);message.value='Reserva eliminada'}catch(e){message.value=e.response?.data?.detail||e.message}finally{busy.value=false}
}
</script>
<template>
<h2>Nueva reserva</h2>
<p v-if="store.loading">Cargando...</p><p v-if="store.error" role="alert">{{store.error}}</p>
<form @submit.prevent="submit">
<label for="room">Sala</label><select id="room" v-model="room" required><option value="" disabled>Seleccione</option><option v-for="r in store.rooms" :key="r.id" :value="r.id">{{r.name}} ({{r.capacity}})</option></select>
<label for="count">Asistentes</label><input id="count" type="number" min="1" v-model.number="count" required>
<label for="date">Fecha y hora local</label><input id="date" type="datetime-local" v-model="date" required>
<button :disabled="busy||store.loading">Guardar</button>
</form>
<p role="status">{{message}}</p>
<h2>Reservas</h2><label for="filter">Filtrar sala</label><select id="filter" v-model="filter"><option value="">Todas</option><option v-for="r in store.rooms" :key="r.id" :value="r.id">{{r.name}}</option></select>
<p v-if="!visible.length&&!store.loading">Sin reservas</p>
<ul><li v-for="b in visible" :key="b.id">{{store.rooms.find(r=>r.id===b.roomId)?.name||'Sala'}} · {{b.attendees}} · {{new Date(b.startsAt).toLocaleString()}} <button :disabled="busy" @click="remove(b.id)">Eliminar</button></li></ul>
</template>
