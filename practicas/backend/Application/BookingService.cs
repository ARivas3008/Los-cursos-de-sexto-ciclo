using Microsoft.EntityFrameworkCore;
using Microsoft.Data.Sqlite;
using BookingCenter.Domain;
using BookingCenter.Infrastructure;
namespace BookingCenter.Application;
public record CreateBooking(int RoomId,int Attendees,DateTimeOffset StartsAt);
public record BookingView(int Id,int RoomId,int Attendees,DateTime StartsAt);
public sealed class ConflictException(string message):Exception(message) {}
public sealed class BookingService(BookingDb db){
    private static BookingView View(Booking b)=>new(b.Id,b.RoomId,b.Attendees,DateTime.SpecifyKind(b.StartsAt,DateTimeKind.Utc));
    public async Task<List<BookingView>> List(int? roomId,CancellationToken ct){
        var q=db.Bookings.AsNoTracking();
        if(roomId.HasValue)q=q.Where(b=>b.RoomId==roomId.Value);
        return (await q.OrderBy(b=>b.StartsAt).ToListAsync(ct)).Select(View).ToList();
    }
    public async Task<BookingView?> Find(int id,CancellationToken ct){
        var b=await db.Bookings.AsNoTracking().SingleOrDefaultAsync(x=>x.Id==id,ct);
        return b is null?null:View(b);
    }
    public async Task<BookingView> Create(CreateBooking command,CancellationToken ct){
        var room=await db.Rooms.FindAsync(new object[]{command.RoomId},ct);
        if(room is null)throw new KeyNotFoundException("Sala inexistente.");
        var b=new Booking(room.Id,command.Attendees,command.StartsAt,room.Capacity,DateTimeOffset.UtcNow);
        db.Bookings.Add(b);
        try{await db.SaveChangesAsync(ct);}
        catch(DbUpdateException e) when(e.InnerException is SqliteException sql && sql.SqliteExtendedErrorCode==2067){
            throw new ConflictException("Sala ocupada en ese instante.");
        }
        return View(b);
    }
    public async Task<bool> Delete(int id,CancellationToken ct){
        var b=await db.Bookings.FindAsync(new object[]{id},ct);
        if(b is null)return false;
        db.Bookings.Remove(b);await db.SaveChangesAsync(ct);return true;
    }
}
