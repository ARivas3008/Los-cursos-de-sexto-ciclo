namespace BookingCenter.Domain;
public sealed class Room {
    public int Id {get;set;}
    public string Name {get;set;}="";
    public int Capacity {get;set;}
}
public sealed class Booking {
    public int Id {get;private set;}
    public int RoomId {get;private set;}
    public int Attendees {get;private set;}
    public DateTime StartsAt {get;private set;}
    private Booking(){}
    public Booking(int roomId,int attendees,DateTimeOffset startsAt,int capacity,DateTimeOffset now){
        if(roomId<=0 || attendees<1 || attendees>capacity || startsAt<=now)
            throw new ArgumentException("Reserva inválida: aforo o fecha.");
        RoomId=roomId;Attendees=attendees;StartsAt=startsAt.UtcDateTime;
    }
}
