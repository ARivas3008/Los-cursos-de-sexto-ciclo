using Microsoft.EntityFrameworkCore;
using BookingCenter.Domain;
namespace BookingCenter.Infrastructure;
public sealed class BookingDb(DbContextOptions<BookingDb> options):DbContext(options){
    public DbSet<Room> Rooms=>Set<Room>();
    public DbSet<Booking> Bookings=>Set<Booking>();
    protected override void OnModelCreating(ModelBuilder m){
        m.Entity<Room>().Property(x=>x.Name).IsRequired().HasMaxLength(100);
        m.Entity<Booking>().HasOne<Room>().WithMany().HasForeignKey(x=>x.RoomId).OnDelete(DeleteBehavior.Restrict);
        m.Entity<Booking>().HasIndex(x=>new{x.RoomId,x.StartsAt}).IsUnique();
    }
}
