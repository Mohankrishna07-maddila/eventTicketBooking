from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend_mohan.routes import auth, events, bookings, payments

HOST = "127.0.0.1"
PORT = 8000

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: print clickable URLs
    print("\n" + "="*50)
    print("  🚀 Event Ticket Booking API is running!")
    print("="*50)
    print(f"  Backend API  : http://{HOST}:{PORT}")
    print(f"  API Docs     : http://{HOST}:{PORT}/docs")
    print(f"  Frontend     : http://localhost:8080")
    print("="*50 + "\n")
    yield
    # Shutdown (nothing to clean up)

app = FastAPI(
    lifespan=lifespan,
    title="Event Ticket Booking System API",
    description="Backend API for managing authentication, event listings, and ticket bookings using Supabase.",
    version="1.0.0"
)

# Configure CORS so the frontend application can securely call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this to specific URLs in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)
app.include_router(payments.router)

@app.get("/")
async def root():
    return {
        "message": "Welcome to the Event Ticket Booking System API!",
        "documentation": "/docs",
        "status": "online"
    }
