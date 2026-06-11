import pytest
import asyncio
from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport

# 1. Define a robust Mock Supabase Client
class MockAuthResponse:
    def __init__(self, user=None, session=None):
        self.user = user
        self.session = session

class MockUser:
    def __init__(self, id, email, username=None):
        self.id = id
        self.email = email
        self.user_metadata = {"username": username} if username else {}

class MockSession:
    def __init__(self, access_token):
        self.access_token = access_token

class MockQueryBuilder:
    def __init__(self, table_name, mock_db):
        self.table_name = table_name
        self.mock_db = mock_db
        self.filters = {}
        self.order_by = None
        self.limit_val = None
        self.is_insert = False
        self.is_update = False
        self.payload = None

    def select(self, columns="*"):
        return self

    def insert(self, data):
        self.is_insert = True
        self.payload = data
        return self

    def update(self, data):
        self.is_update = True
        self.payload = data
        return self

    def eq(self, column, value):
        self.filters[column] = value
        return self

    def ilike(self, column, value):
        self.filters[column] = ("ilike", value)
        return self

    def order(self, column, desc=False):
        self.order_by = (column, desc)
        return self

    def limit(self, value):
        self.limit_val = value
        return self

    def execute(self):
        class Result:
            def __init__(self, data):
                self.data = data

        # Return mock data based on the action and table
        if self.is_insert:
            # Add to memory db
            default_now = "2026-06-10T07:45:00Z"
            
            def make_item(item_payload):
                item = {
                    "id": "mock-uuid-gen",
                    "created_at": default_now,
                    **item_payload
                }
                if self.table_name == "bookings":
                    item.setdefault("booking_date", default_now)
                elif self.table_name == "login_history":
                    item.setdefault("login_time", default_now)
                return item

            if isinstance(self.payload, list):
                inserted = [make_item(item) for item in self.payload]
                self.mock_db[self.table_name].extend(inserted)
                return Result(inserted)
            else:
                inserted_item = make_item(self.payload)
                self.mock_db[self.table_name].append(inserted_item)
                return Result([inserted_item])
                
        elif self.is_update:
            updated = []
            for item in self.mock_db[self.table_name]:
                match = True
                for col, val in self.filters.items():
                    if isinstance(val, tuple) and val[0] == "ilike":
                        if str(item.get(col)).lower() != str(val[1]).lower():
                            match = False
                            break
                    else:
                        if item.get(col) != val:
                            match = False
                            break
                if match:
                    item.update(self.payload)
                    updated.append(item)
            return Result(updated)

        else:
            # Query (Select)
            results = [dict(r) for r in self.mock_db.get(self.table_name, [])]
            
            # Apply filters
            for col, val in self.filters.items():
                if isinstance(val, tuple) and val[0] == "ilike":
                    results = [r for r in results if str(r.get(col)).lower() == str(val[1]).lower()]
                else:
                    results = [r for r in results if r.get(col) == val]
                
            # If joining events in bookings
            if self.table_name == "bookings":
                for booking in results:
                    event_id = booking.get("event_id")
                    events = self.mock_db.get("events", [])
                    matching_events = [e for e in events if e.get("id") == event_id]
                    if matching_events:
                        booking["events"] = matching_events[0]
            
            # If joining bookings in events (with profiles)
            if self.table_name == "events":
                for event in results:
                    event_id = event.get("id")
                    bookings = self.mock_db.get("bookings", [])
                    matching_bookings = [dict(b) for b in bookings if b.get("event_id") == event_id]
                    for mb in matching_bookings:
                        user_id = mb.get("user_id")
                        profiles = self.mock_db.get("profiles", [])
                        matching_profiles = [p for p in profiles if p.get("id") == user_id]
                        if matching_profiles:
                            mb["profiles"] = matching_profiles[0]
                        else:
                            mb["profiles"] = {"username": "testuser", "email": "test@example.com"}
                    event["bookings"] = matching_bookings
            
            # Apply order
            if self.order_by:
                col, desc = self.order_by
                results.sort(key=lambda x: x.get(col, ""), reverse=desc)
                
            if self.limit_val:
                results = results[:self.limit_val]
                
            return Result(results)

class MockSupabaseClient:
    def __init__(self):
        # In-memory database tables
        self.mock_db = {
            "profiles": [],
            "login_history": [],
            "events": [
                {
                    "id": "event-1",
                    "title": "Mock Concert",
                    "description": "Mock description",
                    "event_date": "2026-07-15T19:00:00Z",
                    "venue": "Mock Arena",
                    "event_type": "Concert",
                    "organizer_name": "Mock Org",
                    "general_price": 50.00,
                    "general_total_seats": 100,
                    "general_available_seats": 100,
                    "vip_price": 150.00,
                    "vip_total_seats": 20,
                    "vip_available_seats": 20,
                    "created_at": "2026-06-10T07:45:00Z"
                },
                {
                    "id": "event-2",
                    "title": "Mock Tech Show",
                    "description": "Mock description",
                    "event_date": "2026-08-10T09:00:00Z",
                    "venue": "Mock Hall",
                    "event_type": "Workshop",
                    "organizer_name": "Mock Tech",
                    "general_price": 100.00,
                    "general_total_seats": 50,
                    "general_available_seats": 0, # Sold out general
                    "vip_price": 300.00,
                    "vip_total_seats": 10,
                    "vip_available_seats": 0, # Sold out VIP
                    "created_at": "2026-06-10T07:45:00Z"
                }
            ],
            "bookings": []
        }
        self.auth = MagicMock()
        self.auth.sign_up.side_effect = self.mock_signup
        self.auth.sign_in_with_password.side_effect = self.mock_login
        self.auth.reset_password_for_email = MagicMock(return_value=None)

    def table(self, table_name):
        if table_name not in self.mock_db:
            self.mock_db[table_name] = []
        return MockQueryBuilder(table_name, self.mock_db)

    def mock_signup(self, params):
        email = params.get("email")
        password = params.get("password")
        username = params.get("options", {}).get("data", {}).get("username", "testuser")
        
        user_id = f"user-{username}"
        user = MockUser(user_id, email, username)
        
        # Simulate trigger handle_new_user inserting to profiles table
        self.mock_db["profiles"].append({
            "id": user_id,
            "username": username,
            "email": email,
            "created_at": "2026-06-10T07:45:00Z"
        })
        
        return MockAuthResponse(user=user)

    def mock_login(self, params):
        email = params.get("email")
        password = params.get("password")
        
        # Check if user profile exists
        user_profile = None
        for profile in self.mock_db["profiles"]:
            if profile["email"] == email:
                user_profile = profile
                break
        
        if not user_profile:
            # Create a mock one if not exists (for easy testing without manual signup first)
            user_profile = {
                "id": "user-test",
                "username": "testuser",
                "email": email,
                "created_at": "2026-06-10T07:45:00Z"
            }
            self.mock_db["profiles"].append(user_profile)
            
        user = MockUser(user_profile["id"], user_profile["email"], user_profile["username"])
        session = MockSession("mock-jwt-token")
        return MockAuthResponse(user=user, session=session)

# 2. Patch config.supabase BEFORE importing the app
@pytest.fixture(scope="session", autouse=True)
def mock_supabase(session_mocker):
    mock_client = MockSupabaseClient()
    session_mocker.patch("backend_mohan.config.supabase", mock_client)
    session_mocker.patch("backend_mohan.routes.auth.supabase", mock_client)
    session_mocker.patch("backend_mohan.routes.events.supabase", mock_client)
    session_mocker.patch("backend_mohan.routes.bookings.supabase", mock_client)
    return mock_client

@pytest.fixture
def client():
    # Import inside fixture to ensure mock patching happens first
    from backend_mohan.main import app
    return TestClient(app)

@pytest.fixture
async def async_client():
    from backend_mohan.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
