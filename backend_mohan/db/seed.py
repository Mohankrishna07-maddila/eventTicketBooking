import sys
import os
from datetime import datetime, timedelta, timezone

# Ensure python knows where to import backend_mohan from
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend_mohan.config import supabase

# Sample mock events data with General/VIP tickets, organizers, and categories
MOCK_EVENTS = [
    {
        "title": "Sunburn Music Festival",
        "description": "The ultimate electronic dance music experience featuring world-class DJs and stunning stage production.",
        "event_date": (datetime.now(timezone.utc) + timedelta(days=15)).replace(hour=18, minute=0, second=0, microsecond=0).isoformat(),
        "venue": "Goa Beach Arena",
        "event_type": "Concert",
        "organizer_name": "Percept Live",
        "general_price": 1499.00,
        "general_total_seats": 400,
        "general_available_seats": 400,
        "vip_price": 3999.00,
        "vip_total_seats": 100,
        "vip_available_seats": 100
    },
    {
        "title": "AI & Web3 Hackathon 2026",
        "description": "Join developers and designers to build decentralized AI solutions in this intensive 48-hour workshop.",
        "event_date": (datetime.now(timezone.utc) + timedelta(days=22)).replace(hour=9, minute=0, second=0, microsecond=0).isoformat(),
        "venue": "Hackerspace Tech Park, Bengaluru",
        "event_type": "Workshop",
        "organizer_name": "DevsIndia",
        "general_price": 299.00,
        "general_total_seats": 150,
        "general_available_seats": 150,
        "vip_price": 999.00,
        "vip_total_seats": 50,
        "vip_available_seats": 50
    },
    {
        "title": "Startup Founders Meetup",
        "description": "Network with startup founders, venture capitalists, and industry experts. Pitch sessions and interactive Q&A.",
        "event_date": (datetime.now(timezone.utc) + timedelta(days=8)).replace(hour=17, minute=30, second=0, microsecond=0).isoformat(),
        "venue": "WeWork Conference Hall, Mumbai",
        "event_type": "Meetup",
        "organizer_name": "NetworkX Forum",
        "general_price": 499.00,
        "general_total_seats": 80,
        "general_available_seats": 80,
        "vip_price": 1499.00,
        "vip_total_seats": 20,
        "vip_available_seats": 20
    },
    {
        "title": "IPL T20 Cricket Match",
        "description": "Watch the high-octane local derby live under lights. Experience premium stadium atmosphere.",
        "event_date": (datetime.now(timezone.utc) + timedelta(days=12)).replace(hour=19, minute=30, second=0, microsecond=0).isoformat(),
        "venue": "Wankhede Stadium, Mumbai",
        "event_type": "Sports",
        "organizer_name": "BCCI Events",
        "general_price": 800.00,
        "general_total_seats": 1000,
        "general_available_seats": 1000,
        "vip_price": 4500.00,
        "vip_total_seats": 200,
        "vip_available_seats": 200
    },
    {
        "title": "Stand-up Special with Zakir",
        "description": "An evening of relatable comedy and storytelling with India's favorite standup comedian.",
        "event_date": (datetime.now(timezone.utc) + timedelta(days=6)).replace(hour=20, minute=0, second=0, microsecond=0).isoformat(),
        "venue": "Shilpakala Vedika, Hyderabad",
        "event_type": "Comedy",
        "organizer_name": "Comedy Shots India",
        "general_price": 699.00,
        "general_total_seats": 250,
        "general_available_seats": 250,
        "vip_price": 1999.00,
        "vip_total_seats": 50,
        "vip_available_seats": 50
    },
    {
        "title": "Rock On Live Concert",
        "description": "Iconic rock band performs their hit tracks live in a stellar multi-city tour.",
        "event_date": (datetime.now(timezone.utc) + timedelta(days=30)).replace(hour=19, minute=0, second=0, microsecond=0).isoformat(),
        "venue": "Jawaharlal Nehru Stadium, Delhi",
        "event_type": "Concert",
        "organizer_name": "Hard Rock Entertainment",
        "general_price": 999.00,
        "general_total_seats": 300,
        "general_available_seats": 300,
        "vip_price": 2999.00,
        "vip_total_seats": 80,
        "vip_available_seats": 80
    },
    {
        "title": "UI/UX Design Masterclass",
        "description": "Level up your design skills. Learn Figma prototyping, wireframing, and user research from professionals.",
        "event_date": (datetime.now(timezone.utc) + timedelta(days=40)).replace(hour=10, minute=0, second=0, microsecond=0).isoformat(),
        "venue": "Innov8 Hub, Noida",
        "event_type": "Workshop",
        "organizer_name": "Design Academy",
        "general_price": 399.00,
        "general_total_seats": 100,
        "general_available_seats": 100,
        "vip_price": 1199.00,
        "vip_total_seats": 30,
        "vip_available_seats": 30
    },
    {
        "title": "Tech Career Fair 2026",
        "description": "Meet hiring managers from top product companies. Networking sessions and mock interviews included.",
        "event_date": (datetime.now(timezone.utc) + timedelta(days=18)).replace(hour=10, minute=0, second=0, microsecond=0).isoformat(),
        "venue": "Nesco Center, Mumbai",
        "event_type": "Meetup",
        "organizer_name": "TalentForge",
        "general_price": 0.00,
        "general_total_seats": 500,
        "general_available_seats": 500,
        "vip_price": 499.00,
        "vip_total_seats": 100,
        "vip_available_seats": 100
    },
    {
        "title": "Pro Kabaddi League Finals",
        "description": "The peak of local kabaddi league. Witness the top two teams battle for the champion trophy.",
        "event_date": (datetime.now(timezone.utc) + timedelta(days=25)).replace(hour=19, minute=0, second=0, microsecond=0).isoformat(),
        "venue": "Tau Devi Lal Stadium, Gurugram",
        "event_type": "Sports",
        "organizer_name": "Mashal Sports Ltd.",
        "general_price": 350.00,
        "general_total_seats": 400,
        "general_available_seats": 400,
        "vip_price": 1500.00,
        "vip_total_seats": 100,
        "vip_available_seats": 100
    },
    {
        "title": "Comic Arena: Open Mic Night",
        "description": "Watch rising stars and seasoned pros test out new jokes. Hilarious, unpredictable fun.",
        "event_date": (datetime.now(timezone.utc) + timedelta(days=5)).replace(hour=20, minute=30, second=0, microsecond=0).isoformat(),
        "venue": "The Canvas Laugh Club, Mumbai",
        "event_type": "Comedy",
        "organizer_name": "Punchlines Club",
        "general_price": 199.00,
        "general_total_seats": 120,
        "general_available_seats": 120,
        "vip_price": 499.00,
        "vip_total_seats": 30,
        "vip_available_seats": 30
    }
]
MOCK_PROFILES = [
    {
        "id": "e0000000-0000-0000-0000-000000000001",
        "username": "Percept Live",
        "email": "percept@example.com",
        "password": "password123"
    },
    {
        "id": "e0000000-0000-0000-0000-000000000002",
        "username": "DevsIndia",
        "email": "devsindia@example.com",
        "password": "password123"
    },
    {
        "id": "e0000000-0000-0000-0000-000000000003",
        "username": "NetworkX Forum",
        "email": "networkx@example.com",
        "password": "password123"
    },
    {
        "id": "e0000000-0000-0000-0000-000000000004",
        "username": "BCCI Events",
        "email": "bcci@example.com",
        "password": "password123"
    },
    {
        "id": "e0000000-0000-0000-0000-000000000005",
        "username": "Comedy Shots India",
        "email": "comedy@example.com",
        "password": "password123"
    },
    {
        "id": "e0000000-0000-0000-0000-000000000006",
        "username": "Hard Rock Entertainment",
        "email": "hardrock@example.com",
        "password": "password123"
    },
    {
        "id": "e0000000-0000-0000-0000-000000000007",
        "username": "Design Academy",
        "email": "design@example.com",
        "password": "password123"
    },
    {
        "id": "e0000000-0000-0000-0000-000000000008",
        "username": "TalentForge",
        "email": "talentforge@example.com",
        "password": "password123"
    },
    {
        "id": "e0000000-0000-0000-0000-000000000009",
        "username": "Mashal Sports Ltd.",
        "email": "mashal@example.com",
        "password": "password123"
    },
    {
        "id": "e0000000-0000-0000-0000-000000000010",
        "username": "Punchlines Club",
        "email": "punchlines@example.com",
        "password": "password123"
    }
]

def seed_database():
    print("Checking database events table...")
    if not supabase:
        print("Error: Supabase client is not initialized. Please configure .env keys.")
        return

    try:
        # Seeding profiles first to avoid orphans if there were any issues
        print("Seeding mock organizer profiles...")
        # Clear existing mock profiles
        supabase.table("profiles").delete().like("email", "%@example.com").execute()
        
        # Insert mock organizer profiles
        profile_res = supabase.table("profiles").insert(MOCK_PROFILES).execute()
        if profile_res.data:
            print(f"Success! Seeded {len(profile_res.data)} mock organizer profiles.")
        else:
            print("Failed to seed mock profiles.")

        # Check if events already exist
        existing = supabase.table("events").select("id").limit(1).execute()
        if existing.data:
            print("Database already contains events. Clearing existing events to re-seed...")
            # Deleting all events (will cascade delete bookings)
            supabase.table("events").delete().neq("id", "00000000-0000-0000-0000-000000000000").execute()

        print("Seeding 10 mock events data into Supabase...")
        result = supabase.table("events").insert(MOCK_EVENTS).execute()
        
        if result.data:
            print(f"Success! Seeded {len(result.data)} mock events successfully.")
            for event in result.data:
                event_dict = dict(event)  # type: ignore[arg-type]
                print(f" - [{event_dict['id']}] {event_dict['title']} at {event_dict['venue']}")
        else:
            print("Failed to seed events. No data was returned.")
    except Exception as e:
        print(f"Error seeding database: {e}")

if __name__ == "__main__":
    seed_database()
