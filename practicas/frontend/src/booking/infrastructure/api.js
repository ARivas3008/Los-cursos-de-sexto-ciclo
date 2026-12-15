import axios from 'axios'
import {Booking} from '../domain/booking.js'
const http=axios.create({baseURL:import.meta.env.VITE_API_URL||'http://localhost:5080/api/v1',timeout:5000})
export const toEntity=r=>new Booking(r)
export const api={
  rooms:()=>http.get('/rooms'),
  bookings:()=>http.get('/bookings'),
  create:b=>http.post('/bookings',{roomId:b.roomId,attendees:b.attendees,startsAt:b.startsAt}),
  remove:id=>http.delete('/bookings/'+id)
}
