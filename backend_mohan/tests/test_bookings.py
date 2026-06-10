from fastapi import status

def test_create_booking_general_success(client):
    # Book 2 General tickets for "Mock Concert" (event-1, starts with 100 general tickets, price 50.0)
    booking_payload = {
        "user_id": "user-test",
        "event_id": "event-1",
        "ticket_type": "General",
        "tickets_count": 2
    }
    
    response = client.post("/bookings", json=booking_payload)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["tickets_count"] == 2
    assert data["ticket_type"] == "General"
    assert data["total_price"] == 100.0
    assert data["event_details"]["title"] == "Mock Concert"
    assert data["event_id"] == "event-1"
    
    # Check that available general tickets decreased from 100 to 98
    events_response = client.get("/events")
    events = events_response.json()
    event_1 = [e for e in events if e["id"] == "event-1"][0]
    assert event_1["general_available_seats"] == 98
    assert event_1["vip_available_seats"] == 20 # VIP remains unchanged

def test_create_booking_vip_success(client):
    # Book 1 VIP ticket for "Mock Concert" (event-1, starts with 20 VIP tickets, price 150.0)
    booking_payload = {
        "user_id": "user-test",
        "event_id": "event-1",
        "ticket_type": "VIP",
        "tickets_count": 1
    }
    
    response = client.post("/bookings", json=booking_payload)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["tickets_count"] == 1
    assert data["ticket_type"] == "VIP"
    assert data["total_price"] == 150.0
    assert data["event_details"]["title"] == "Mock Concert"
    
    # Check that available VIP tickets decreased from 20 to 19
    events_response = client.get("/events")
    events = events_response.json()
    event_1 = [e for e in events if e["id"] == "event-1"][0]
    assert event_1["vip_available_seats"] == 19

def test_create_booking_insufficient_tickets(client):
    # Attempt to book 10 tickets for a sold-out event (event-2 is sold out for both General and VIP)
    booking_payload = {
        "user_id": "user-test",
        "event_id": "event-2",
        "ticket_type": "General",
        "tickets_count": 10
    }
    
    response = client.post("/bookings", json=booking_payload)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Not enough tickets available" in response.json()["detail"]

def test_create_booking_invalid_type(client):
    # Attempt to book with invalid ticket type
    booking_payload = {
        "user_id": "user-test",
        "event_id": "event-1",
        "ticket_type": "SuperVIP",
        "tickets_count": 2
    }
    
    response = client.post("/bookings", json=booking_payload)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Invalid ticket type" in response.json()["detail"]

def test_create_booking_zero_quantity(client):
    # Attempt to book with 0 tickets ( FastAPI Pydantic should trigger 422, or we handle it in route )
    booking_payload = {
        "user_id": "user-test",
        "event_id": "event-1",
        "ticket_type": "General",
        "tickets_count": 0
    }
    
    response = client.post("/bookings", json=booking_payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

def test_get_user_bookings(client):
    # Fetch bookings for user-test (we just created successful bookings for event-1)
    response = client.get("/bookings/user-test")
    assert response.status_code == status.HTTP_200_OK
    bookings = response.json()
    assert len(bookings) >= 1
    
    booking = bookings[0]
    assert booking["user_id"] == "user-test"
    assert booking["event_details"] is not None
    assert booking["event_details"]["title"] == "Mock Concert"
