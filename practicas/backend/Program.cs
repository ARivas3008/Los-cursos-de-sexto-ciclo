using Microsoft.EntityFrameworkCore;
using Scalar.AspNetCore;
using BookingCenter.Domain;
using BookingCenter.Infrastructure;
using BookingCenter.Application;

var builder=WebApplication.CreateBuilder(args);
builder.Services.AddDbContext<BookingDb>(o=>o.UseSqlite("Data Source=booking.db"));
builder.Services.AddScoped<BookingService>();
builder.Services.AddControllers();
builder.Services.AddOpenApi();
builder.Services.AddCors(o=>o.AddPolicy("Local",p=>p.WithOrigins("http://localhost:5173").AllowAnyHeader().AllowAnyMethod()));
var app=builder.Build();
using(var scope=app.Services.CreateScope()){
    var db=scope.ServiceProvider.GetRequiredService<BookingDb>();
    await db.Database.EnsureCreatedAsync();
    if(!await db.Rooms.AnyAsync()){
        db.Rooms.AddRange(new Room {Name="Aula A",Capacity=6},new Room{Name="Aula B",Capacity=15});
        await db.SaveChangesAsync();
    }
}
app.UseCors("Local");
app.MapOpenApi();
app.MapScalarApiReference();
app.MapControllers();
app.Run();
