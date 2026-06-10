from fastapi import status

def test_get_events(client):
    response = client.get("/events")
    assert response.status_code == status.HTTP_200_OK
    events = response.json()
    assert len(events) >= 2
    
    # Check that our mock events are returned
    titles = [event["title"] for event in events]
    assert "Mock Concert" in titles
    assert "Mock Tech Show" in titles
    
    # Verify properties
    event = events[0]
    assert "id" in event
    assert "general_available_seats" in event
    assert "general_price" in event
    assert "vip_available_seats" in event
    assert "vip_price" in event
    assert "event_type" in event
    assert "organizer_name" in event

def test_create_event(client):
    new_event = {
        "title": "Summer Festival",
        "description": "Outdoor summer music festival",
        "event_date": "2026-08-20T17:00:00Z",
        "venue": "City Park",
        "event_type": "Concert",
        "organizer_name": "Summer Org",
        "general_price": 35.50,
        "general_total_seats": 200,
        "vip_price": 100.00,
        "vip_total_seats": 50
    }
    
    response = client.post("/events", json=new_event)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["title"] == "Summer Festival"
    assert data["general_total_seats"] == 200
    assert data["general_available_seats"] == 200
    assert data["vip_total_seats"] == 50
    assert data["vip_available_seats"] == 50
    assert data["general_price"] == 35.50
    assert data["vip_price"] == 100.00
    assert "id" in data

def test_get_events_dashboard(client):
    response = client.get("/events/dashboard")
    assert response.status_code == status.HTTP_200_OK
    dashboard = response.json()
    assert len(dashboard) >= 2
    
    event_dash = dashboard[0]
    assert "general_sold" in event_dash
    assert "vip_sold" in event_dash
    assert "total_revenue" in event_dash
    assert "bookings" in event_dash
