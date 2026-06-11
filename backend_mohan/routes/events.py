from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Any, List, Optional, cast
from decimal import Decimal
from backend_mohan.config import supabase

router = APIRouter(prefix="/events", tags=["Events"])

class EventCreateRequest(BaseModel):
    title: str = Field(..., max_length=255)
    description: Optional[str] = None
    event_date: datetime
    venue: str = Field(..., max_length=255)
    event_type: str = Field(..., max_length=100) # Concert/Workshop/Meetup/Sports/Comedy
    organizer_name: str = Field(..., max_length=255)
    general_price: Decimal = Field(..., ge=Decimal("0.00"))
    general_total_seats: int = Field(..., ge=0)
    vip_price: Decimal = Field(..., ge=Decimal("0.00"))
    vip_total_seats: int = Field(..., ge=0)

class EventResponse(BaseModel):
    id: str
    title: str
    description: Optional[str]
    event_date: datetime
    venue: str
    event_type: str
    organizer_name: str
    general_price: float
    general_total_seats: int
    general_available_seats: int
    vip_price: float
    vip_total_seats: int
    vip_available_seats: int
    created_at: datetime

# Pydantic schemas for Dashboard response
class BookingBrief(BaseModel):
    id: str
    username: str
    email: str
    ticket_type: str
    tickets_count: int
    total_price: float
    booking_date: datetime

class EventDashboardResponse(BaseModel):
    id: str
    title: str
    event_date: datetime
    venue: str
    event_type: str
    organizer_name: str
    general_price: float
    general_total_seats: int
    general_available_seats: int
    general_sold: int
    general_revenue: float
    vip_price: float
    vip_total_seats: int
    vip_available_seats: int
    vip_sold: int
    vip_revenue: float
    total_sold: int
    total_revenue: float
    bookings: List[BookingBrief]

@router.get("", response_model=List[EventResponse])
async def get_events():
    try:
        # Fetch events ordered by event_date ascending
        result = supabase.table("events").select("*").order("event_date").execute()
        
        events = []
        for _row in result.data:
            row = cast(dict[str, Any], _row)
            events.append(EventResponse(
                id=row["id"],
                title=row["title"],
                description=row.get("description"),
                event_date=datetime.fromisoformat(row["event_date"]),
                venue=row["venue"],
                event_type=row["event_type"],
                organizer_name=row["organizer_name"],
                general_price=float(row["general_price"]),
                general_total_seats=row["general_total_seats"],
                general_available_seats=row["general_available_seats"],
                vip_price=float(row["vip_price"]),
                vip_total_seats=row["vip_total_seats"],
                vip_available_seats=row["vip_available_seats"],
                created_at=datetime.fromisoformat(row["created_at"])
            ))
        return events
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.get("/dashboard", response_model=List[EventDashboardResponse])
async def get_events_dashboard(organizer_name: Optional[str] = None):
    try:
        # Fetch events along with their bookings and user profiles
        query = supabase.table("events").select("*, bookings(*, profiles(username, email))").order("event_date")
        if organizer_name:
            query = query.ilike("organizer_name", organizer_name)
        result = query.execute()
        
        dashboard_list = []
        for _row in result.data:
            row = cast(dict[str, Any], _row)
            general_sold = row["general_total_seats"] - row["general_available_seats"]
            general_revenue = general_sold * float(row["general_price"])
            
            vip_sold = row["vip_total_seats"] - row["vip_available_seats"]
            vip_revenue = vip_sold * float(row["vip_price"])
            
            total_sold = general_sold + vip_sold
            total_revenue = general_revenue + vip_revenue
            
            bookings_list = []
            raw_bookings = cast(list[dict[str, Any]], row.get("bookings") or [])
            # Sort raw bookings descending by date
            raw_bookings.sort(key=lambda x: x.get("booking_date", ""), reverse=True)

            for b in raw_bookings:
                profile = cast(dict[str, Any], b.get("profiles") or {})
                username = profile.get("username", "Guest")
                email = profile.get("email", "N/A")
                
                bookings_list.append(BookingBrief(
                    id=b["id"],
                    username=username,
                    email=email,
                    ticket_type=b["ticket_type"],
                    tickets_count=b["tickets_count"],
                    total_price=float(b["total_price"]),
                    booking_date=datetime.fromisoformat(b["booking_date"])
                ))
                
            dashboard_list.append(EventDashboardResponse(
                id=row["id"],
                title=row["title"],
                event_date=datetime.fromisoformat(row["event_date"]),
                venue=row["venue"],
                event_type=row["event_type"],
                organizer_name=row["organizer_name"],
                general_price=float(row["general_price"]),
                general_total_seats=row["general_total_seats"],
                general_available_seats=row["general_available_seats"],
                general_sold=general_sold,
                general_revenue=general_revenue,
                vip_price=float(row["vip_price"]),
                vip_total_seats=row["vip_total_seats"],
                vip_available_seats=row["vip_available_seats"],
                vip_sold=vip_sold,
                vip_revenue=vip_revenue,
                total_sold=total_sold,
                total_revenue=total_revenue,
                bookings=bookings_list
            ))
        return dashboard_list
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(body: EventCreateRequest):
    try:
        event_data = {
            "title": body.title,
            "description": body.description,
            "event_date": body.event_date.isoformat(),
            "venue": body.venue,
            "event_type": body.event_type,
            "organizer_name": body.organizer_name,
            "general_price": float(body.general_price),
            "general_total_seats": body.general_total_seats,
            "general_available_seats": body.general_total_seats,
            "vip_price": float(body.vip_price),
            "vip_total_seats": body.vip_total_seats,
            "vip_available_seats": body.vip_total_seats
        }
        
        result = supabase.table("events").insert(event_data).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create event."
            )
            
        row = cast(dict[str, Any], result.data[0])
        return EventResponse(
            id=row["id"],
            title=row["title"],
            description=row.get("description"),
            event_date=datetime.fromisoformat(row["event_date"]),
            venue=row["venue"],
            event_type=row["event_type"],
            organizer_name=row["organizer_name"],
            general_price=float(row["general_price"]),
            general_total_seats=row["general_total_seats"],
            general_available_seats=row["general_available_seats"],
            vip_price=float(row["vip_price"]),
            vip_total_seats=row["vip_total_seats"],
            vip_available_seats=row["vip_available_seats"],
            created_at=datetime.fromisoformat(row["created_at"])
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
