export class Booking {
  constructor({id=null,roomId,attendees,startsAt}){
    Object.assign(this,{id,roomId:Number(roomId),attendees:Number(attendees),startsAt})
  }
}
export function validate(b,rooms,now=Date.now()){
  const room=rooms.find(r=>Number(r.id)===b.roomId)
  if(!room)throw new Error('Selecciona una sala')
  if(!Number.isInteger(b.attendees)||b.attendees<1||b.attendees>room.capacity)throw new Error('Aforo inválido')
  if(!(Date.parse(b.startsAt)>now))throw new Error('Fecha futura requerida')
}
