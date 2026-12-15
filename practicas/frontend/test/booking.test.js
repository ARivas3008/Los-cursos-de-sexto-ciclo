import test from 'node:test'
import assert from 'node:assert/strict'
import {Booking,validate} from '../src/booking/domain/booking.js'
const rooms=[{id:1,capacity:6}]
const now=Date.parse('2027-01-01T00:00:00Z')
const input={roomId:1,attendees:3,startsAt:'2027-01-02T00:00:00Z'}
test('reserva válida',()=>assert.doesNotThrow(()=>validate(new Booking(input),rooms,now)))
test('aforo',()=>assert.throws(()=>validate(new Booking({...input,attendees:7}),rooms,now)))
test('fecha',()=>assert.throws(()=>validate(new Booking({...input,startsAt:'2026-01-01'}),rooms,now)))
test('sala inexistente',()=>assert.throws(()=>validate(new Booking({...input,roomId:99}),rooms,now)))
