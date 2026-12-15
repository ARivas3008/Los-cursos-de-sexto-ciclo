using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using BookingCenter.Application;
using BookingCenter.Infrastructure;
namespace BookingCenter.Interfaces;
[ApiController]
[Route("api/v1/rooms")]
public sealed class RoomsController(BookingDb db):ControllerBase{
    [HttpGet] public async Task<IActionResult> List(CancellationToken ct)=>Ok(await db.Rooms.AsNoTracking().ToListAsync(ct));
}
[ApiController]
[Route("api/v1/bookings")]
public sealed class BookingsController(BookingService service):ControllerBase{
    [HttpGet] public async Task<IActionResult> List([FromQuery]int? roomId,CancellationToken ct)=>Ok(await service.List(roomId,ct));
    [HttpGet("{id:int}")] public async Task<IActionResult> Get(int id,CancellationToken ct){
        var b=await service.Find(id,ct);return b is null?NotFound():Ok(b);
    }
    [HttpPost] public async Task<IActionResult> Create(CreateBooking resource,CancellationToken ct){
        try{var b=await service.Create(resource,ct);return CreatedAtAction(nameof(Get),new{id=b.Id},b);}
        catch(KeyNotFoundException e){return Problem(statusCode:404,detail:e.Message);}
        catch(ArgumentException e){return Problem(statusCode:400,detail:e.Message);}
        catch(ConflictException e){return Problem(statusCode:409,detail:e.Message);}
    }
    [HttpDelete("{id:int}")] public async Task<IActionResult> Delete(int id,CancellationToken ct)=>await service.Delete(id,ct)?NoContent():NotFound();
}
