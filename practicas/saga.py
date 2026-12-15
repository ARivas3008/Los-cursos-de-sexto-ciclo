"""Simulación en memoria: no garantiza persistencia ni concurrencia real."""
class Lab:
    def __init__(self):
        self.reservations={};self.vehicles={};self.outbox=[];self.processed=set();self.notified=set()
    def emit(self,event_id,kind,rid,vehicle):
        self.outbox.append((event_id,kind,rid,vehicle))
    def request(self,rid,vehicle):
        if rid in self.reservations:
            if self.reservations[rid]['vehicle']!=vehicle:raise ValueError('ID reutilizado')
            return
        self.reservations[rid]={'vehicle':vehicle,'state':'PENDING'}
        self.emit(f'{rid}:request','REQUESTED',rid,vehicle)
    def handle(self,event):
        eid,kind,rid,v=event
        if eid in self.processed:return
        if kind=='REQUESTED':
            if v not in self.vehicles:
                self.vehicles[v]=rid;self.emit(f'{rid}:reserved','RESERVED',rid,v)
            else:self.emit(f'{rid}:rejected','REJECTED',rid,v)
        elif kind in ('RESERVED','REJECTED'):
            r=self.reservations[rid]
            if r['state']=='PENDING':
                r['state']='CONFIRMED' if kind=='RESERVED' else 'CANCELLED'
                if kind=='RESERVED':self.emit(f'{rid}:notify','CONFIRMED',rid,v)
        elif kind=='CONFIRMED':self.notified.add(rid)
        else:raise ValueError('evento desconocido')
        self.processed.add(eid)
    def drain(self):
        while self.outbox:self.handle(self.outbox.pop(0))
