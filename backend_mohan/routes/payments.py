import os
import uuid
import urllib.parse
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from backend_mohan.config import supabase
from datetime import datetime

# Stripe is an optional dependency — gracefully degrade to mock checkout when unavailable
try:
    import stripe as _stripe_module  # type: ignore
    _stripe = _stripe_module
    _STRIPE_AVAILABLE = True
except ImportError:
    _stripe = None  # type: ignore
    _STRIPE_AVAILABLE = False

from typing import Any, cast

stripe: Any = _stripe


router = APIRouter(prefix="/payments", tags=["Payments"])

STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "")
if _STRIPE_AVAILABLE and STRIPE_SECRET_KEY.startswith("sk_"):
    stripe.api_key = STRIPE_SECRET_KEY

# In-memory database of active sessions for local/mock fallback
MOCK_SESSIONS = {}

class CreatePaymentSessionRequest(BaseModel):
    user_id: str
    event_id: str
    ticket_type: str
    tickets_count: int
    name: str
    email: str

class ConfirmPaymentRequest(BaseModel):
    session_id: str

@router.post("/create-session")
async def create_payment_session(body: CreatePaymentSessionRequest):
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
        # 1. Fetch event to verify availability
        event_result = supabase.table("events").select("*").eq("id", body.event_id).execute()
        if not event_result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found."
            )
        event = cast(dict[str, Any], event_result.data[0])

        if ticket_type_normalized == "VIP":
            available_seats = event["vip_available_seats"]
            price = float(event["vip_price"])
        else:
            available_seats = event["general_available_seats"]
            price = float(event["general_price"])

        # Check availability
        if available_seats < body.tickets_count:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Not enough seats available. Only {available_seats} left for {ticket_type_normalized}."
            )

        total_price = body.tickets_count * price

        # 2. Check if Stripe Secret Key is present and configured
        if _STRIPE_AVAILABLE and STRIPE_SECRET_KEY.startswith("sk_"):
            try:
                session = stripe.checkout.Session.create(
                    payment_method_types=['card'],
                    line_items=[{
                        'price_data': {
                            'currency': 'inr',
                            'product_data': {
                                'name': f"{event['title']} - {ticket_type_normalized} Ticket",
                                'description': f"Ticket for {body.name} ({body.email}) at {event['venue']}",
                            },
                            'unit_amount': int(total_price * 100),  # Stripe expects amount in paisa
                        },
                        'quantity': 1,
                    }],
                    mode='payment',
                    success_url=f"http://127.0.0.1:8080/event.html?status=success&session_id={{CHECKOUT_SESSION_ID}}",
                    cancel_url="http://127.0.0.1:8080/event.html?status=cancel",
                    metadata={
                        "user_id": body.user_id,
                        "event_id": body.event_id,
                        "ticket_type": ticket_type_normalized,
                        "tickets_count": str(body.tickets_count),
                        "name": body.name,
                        "email": body.email,
                        "total_price": str(total_price)
                    }
                )
                return {
                    "is_mock": False,
                    "session_id": session.id,
                    "checkout_url": session.url
                }
            except Exception as stripe_error:
                print(f"Stripe initialization error, falling back to mock: {stripe_error}")

        # Local mock checkout session fallback
        mock_id = f"mock_session_{uuid.uuid4()}"
        MOCK_SESSIONS[mock_id] = {
            "user_id": body.user_id,
            "event_id": body.event_id,
            "ticket_type": ticket_type_normalized,
            "tickets_count": body.tickets_count,
            "name": body.name,
            "email": body.email,
            "event_title": event["title"],
            "total_price": total_price
        }

        # URL-encode parameters for our local checkout fallback page
        encoded_title = urllib.parse.quote(event["title"])
        checkout_url = (
            f"http://127.0.0.1:8080/payment.html"
            f"?session_id={mock_id}"
            f"&event_title={encoded_title}"
            f"&total_price={total_price}"
            f"&tickets_count={body.tickets_count}"
            f"&ticket_type={ticket_type_normalized}"
        )
        return {
            "is_mock": True,
            "session_id": mock_id,
            "checkout_url": checkout_url
        }

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/confirm")
async def confirm_payment(body: ConfirmPaymentRequest):
    session_id = body.session_id.strip()

    try:
        # 1. Determine if real Stripe or Mock
        if session_id.startswith("cs_"):
            if not _STRIPE_AVAILABLE or not STRIPE_SECRET_KEY.startswith("sk_"):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Stripe is not configured on the backend."
                )
            
            session = stripe.checkout.Session.retrieve(session_id)
            if session.payment_status != "paid":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Payment has not been completed."
                )

            metadata = session.metadata
            user_id = metadata["user_id"]
            event_id = metadata["event_id"]
            ticket_type = metadata["ticket_type"]
            tickets_count = int(metadata["tickets_count"])
            name = metadata["name"]
            email = metadata["email"]
            total_price = float(metadata["total_price"])

        elif session_id.startswith("mock_session_"):
            if session_id not in MOCK_SESSIONS:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Session not found or already processed."
                )
            
            session_data = MOCK_SESSIONS.pop(session_id)
            user_id = session_data["user_id"]
            event_id = session_data["event_id"]
            ticket_type = session_data["ticket_type"]
            tickets_count = session_data["tickets_count"]
            name = session_data["name"]
            email = session_data["email"]
            total_price = session_data["total_price"]

        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid session ID format."
            )

        # 2. Re-verify seat availability from Database (concurrency check)
        event_result = supabase.table("events").select("*").eq("id", event_id).execute()
        if not event_result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found."
            )
        event = cast(dict[str, Any], event_result.data[0])

        if ticket_type == "VIP":
            available_seats = event["vip_available_seats"]
            seats_field = "vip_available_seats"
        else:
            available_seats = event["general_available_seats"]
            seats_field = "general_available_seats"

        if available_seats < tickets_count:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Not enough seats available. Only {available_seats} left."
            )

        # 3. Create the Booking entry in Supabase
        booking_data = {
            "user_id": user_id,
            "event_id": event_id,
            "ticket_type": ticket_type,
            "tickets_count": tickets_count,
            "total_price": total_price
        }
        
        booking_result = supabase.table("bookings").insert(booking_data).execute()
        if not booking_result.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to register booking in database."
            )
            
        booking = cast(dict[str, Any], booking_result.data[0])

        # 4. Decrement available seats in Database
        new_available = available_seats - tickets_count
        supabase.table("events").update({
            seats_field: new_available
        }).eq("id", event_id).execute()

        return {
            "message": "Payment confirmed and booking registered successfully!",
            "booking": {
                "id": booking["id"],
                "user_id": booking["user_id"],
                "event_id": booking["event_id"],
                "ticket_type": booking["ticket_type"],
                "tickets_count": booking["tickets_count"],
                "total_price": float(booking["total_price"]),
                "booking_date": booking["booking_date"],
                "event_title": event["title"],
                "venue": event["venue"],
                "event_date": event["event_date"]
            }
        }

    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
