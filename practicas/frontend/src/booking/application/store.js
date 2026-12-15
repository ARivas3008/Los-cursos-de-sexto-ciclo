import {defineStore} from 'pinia'
import {ref} from 'vue'
import {api,toEntity} from '../infrastructure/api.js'
import {validate} from '../domain/booking.js'
export const useBookings=defineStore('bookings',()=>{
  const rooms=ref([]),items=ref([]),loading=ref(false),error=ref('')
  async function load(){
    loading.value=true;error.value=''
    try{const [r,b]=await Promise.all([api.rooms(),api.bookings()]);rooms.value=r.data;items.value=b.data.map(toEntity)}
    catch(e){error.value='No se pudieron cargar datos'}
    finally{loading.value=false}
  }
  async function add(b){validate(b,rooms.value);const r=await api.create(b);items.value.push(toEntity(r.data))}
  async function remove(id){await api.remove(id);items.value=items.value.filter(b=>b.id!==id)}
  return {rooms,items,loading,error,load,add,remove}
})
