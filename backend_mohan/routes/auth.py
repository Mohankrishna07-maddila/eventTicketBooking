from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from typing import Any, cast
import uuid
from backend_mohan.config import supabase

router = APIRouter(prefix="/auth", tags=["Authentication"])

class SignUpRequest(BaseModel):
    username: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class ResetPasswordRequest(BaseModel):
    email: EmailStr

@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(body: SignUpRequest):
    try:
        # Check if email is already registered in profiles
        existing = supabase.table("profiles").select("*").eq("email", body.email).execute()
        if existing.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is already registered."
            )

        # Check if username is already taken in profiles
        existing_user = supabase.table("profiles").select("*").eq("username", body.username).execute()
        if existing_user.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username is already taken."
            )

        new_id = str(uuid.uuid4())

        # Save credentials locally in the profiles table
        user_data = {
            "id": new_id,
            "username": body.username,
            "email": body.email,
            "password": body.password  # Storing plain text password for this demo/local system
        }

        supabase.table("profiles").insert(user_data).execute()

        return {
            "message": "User signed up successfully. Welcome!",
            "user_id": new_id,
            "email": body.email
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/login")
async def login(body: LoginRequest):
    try:
        # Check if email exists in profiles
        result = supabase.table("profiles").select("*").eq("email", body.email).execute()
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials."
            )

        # cast tells the type checker this row is a plain dict (it always is at runtime)
        user = cast(dict[str, Any], result.data[0])

        # Verify password locally
        if user.get("password") != body.password:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials."
            )

        # Log this login action to the login_history table
        try:
            supabase.table("login_history").insert({
                "user_id": user["id"]
            }).execute()
        except Exception as log_error:
            print(f"Failed to log login history: {log_error}")

        return {
            "message": "Login successful",
            "access_token": f"mock-jwt-token-for-{user['id']}",
            "token_type": "bearer",
            "user": {
                "id": user["id"],
                "email": user["email"],
                "username": user["username"]
            }
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/reset-password")
async def reset_password(body: ResetPasswordRequest):
    try:
        # Check if email exists in profiles
        result = supabase.table("profiles").select("*").eq("email", body.email).execute()
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Email not found."
            )
        return {"message": f"Password reset email sent to {body.email} (mocked)"}
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

class UpdatePasswordRequest(BaseModel):
    email: EmailStr
    new_password: str

@router.post("/update-password")
async def update_password(body: UpdatePasswordRequest):
    try:
        # Check if email exists in profiles
        result = supabase.table("profiles").select("*").eq("email", body.email).execute()
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Email not found."
            )
        # Update password
        supabase.table("profiles").update({"password": body.new_password}).eq("email", body.email).execute()
        return {"message": "Password updated successfully."}
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
