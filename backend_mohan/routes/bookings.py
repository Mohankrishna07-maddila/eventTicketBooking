from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Any, List, Optional, cast
from backend_mohan.config import supabase

router = APIRouter(prefix="/bookings", tags=["Bookings"])

class BookingCreateRequest(BaseModel):
    user_id: str
    event_id: str
    ticket_type: str = Field(..., description="Ticket type: General or VIP")
    tickets_count: int = Field(..., gt=0)

class EventBrief(BaseModel):
    id: str
    title: str
    event_date: datetime
    venue: str
    event_type: str
    organizer_name: str
    general_price: float
    vip_price: float

class BookingResponse(BaseModel):
    id: str
    user_id: Optional[str]
    event_id: str
    ticket_type: str
    tickets_count: int
    total_price: float
    booking_date: datetime
    event_details: Optional[EventBrief] = None

@router.post("", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def book_tickets(body: BookingCreateRequest):
    # Standardize ticket type casing
    ticket_type_input = body.ticket_type.strip().upper()
    if ticket_type_input == "GENERAL":
        ticket_type_normalized = "General"
    elif ticket_type_input == "VIP":
        ticket_type_normalized = "VIP"
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid ticket type. Choose 'General' or 'VIP'."
        )

    if body.tickets_count <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ticket quantity must be at least 1."
        )

    try:
        # 1. Fetch the event to check price and ticket availability
        event_result = supabase.table("events").select("*").eq("id", body.event_id).execute()
        
        if not event_result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found."
            )
            
        event = cast(dict[str, Any], event_result.data[0])
        
        # 2. Extract price and available seats depending on type
        if ticket_type_normalized == "VIP":
            available_seats = event["vip_available_seats"]
            price = float(event["vip_price"])
            seats_field = "vip_available_seats"
        else:
            available_seats = event["general_available_seats"]
            price = float(event["general_price"])
            seats_field = "general_available_seats"
        
        # 3. Check ticket availability
        if available_seats < body.tickets_count:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Not enough tickets available. Only {available_seats} left for {ticket_type_normalized}."
            )
            
        # 4. Calculate total price
        total_price = body.tickets_count * price
        
        # 5. Create the booking entry in Supabase
        booking_data = {
            "user_id": body.user_id,
            "event_id": body.event_id,
            "ticket_type": ticket_type_normalized,
            "tickets_count": body.tickets_count,
            "total_price": total_price
        }
    
        
        booking_result = supabase.table("bookings").insert(booking_data).execute()
        
        if not booking_result.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create booking."
            )
            
        booking = cast(dict[str, Any], booking_result.data[0])
        
        # 6. Update the event's available tickets
        new_available = available_seats - body.tickets_count
        supabase.table("events").update({
            seats_field: new_available
        }).eq("id", body.event_id).execute()
        
        return BookingResponse(
            id=booking["id"],
            user_id=booking.get("user_id"),
            event_id=booking["event_id"],
            ticket_type=booking["ticket_type"],
            tickets_count=booking["tickets_count"],
            total_price=float(booking["total_price"]),
            booking_date=datetime.fromisoformat(booking["booking_date"]),
            event_details=EventBrief(
                id=event["id"],
                title=event["title"],
                event_date=datetime.fromisoformat(event["event_date"]),
                venue=event["venue"],
                event_type=event["event_type"],
                organizer_name=event["organizer_name"],
                general_price=float(event["general_price"]),
                vip_price=float(event["vip_price"])
            )
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("/{user_id}", response_model=List[BookingResponse])
async def get_user_bookings(user_id: str):
    try:
        # Fetch bookings for the user, joining event details using Supabase's select syntax
        result = supabase.table("bookings") \
            .select("*, events(*)") \
            .eq("user_id", user_id) \
            .order("booking_date", desc=True) \
            .execute()
            
        bookings = []
        for _row in result.data:
            row = cast(dict[str, Any], _row)
            event_row = cast(dict[str, Any], row.get("events")) if row.get("events") else None
            event_details = None
            
            if event_row:
                event_details = EventBrief(
                    id=event_row["id"],
                    title=event_row["title"],
                    event_date=datetime.fromisoformat(event_row["event_date"]),
                    venue=event_row["venue"],
                    event_type=event_row["event_type"],
                    organizer_name=event_row["organizer_name"],
                    general_price=float(event_row["general_price"]),
                    vip_price=float(event_row["vip_price"])
                )
                
            bookings.append(BookingResponse(
                id=row["id"],
                user_id=row.get("user_id"),
                event_id=row["event_id"],
                ticket_type=row["ticket_type"],
                tickets_count=row["tickets_count"],
                total_price=float(row["total_price"]),
                booking_date=datetime.fromisoformat(row["booking_date"]),
                event_details=event_details
            ))
            
        return bookings
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
