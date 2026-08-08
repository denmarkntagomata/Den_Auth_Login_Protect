"""
main.py
-------
FastAPI Auth API — Sign Up, Log In, Log Out, and route protection,
backed by Supabase Auth as the Identity Provider.

Trust triangle:
    Client -> Supabase (signup/login, gets JWT)
    Client -> This server, Authorization: Bearer <JWT>
    This server -> Supabase (verifies the JWT) -> opens protected door

Run locally:
    uvicorn main:app --reload

Then open http://127.0.0.1:8000/docs — click "Authorize", paste a JWT
from /auth/login, and test /protected/profile directly from the browser.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.responses import Response

from config import PORT
from supabase_client import supabase
from models import AuthCredentials
from auth import get_current_user

app = FastAPI(
    title="Den Auth Login & Protect API",
    description=(
        "FlyRank AI Internship — W4 A1 (BE-03): Supabase-backed "
        "authentication with signup, login, logout, and protected routes."
    ),
    version="1.0.0",
)


@app.on_event("startup")
def on_startup():
    print("Server running and connected to Supabase")


# ---------------------------------------------------------------------------
# Stage 1 — Open Auth: Sign Up & Log In
# ---------------------------------------------------------------------------
@app.post("/auth/signup", status_code=201)
def signup(credentials: AuthCredentials):
    if not credentials.email or not credentials.password:
        raise HTTPException(status_code=400, detail="Email and password are required")

    try:
        result = supabase.auth.sign_up(
            {"email": credentials.email, "password": credentials.password}
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return {"user": result.user}


@app.post("/auth/login")
def login(credentials: AuthCredentials):
    if not credentials.email or not credentials.password:
        raise HTTPException(status_code=400, detail="Email and password are required")

    try:
        result = supabase.auth.sign_in_with_password(
            {"email": credentials.email, "password": credentials.password}
        )
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid login credentials")

    if not result.session:
        raise HTTPException(status_code=401, detail="Invalid login credentials")

    return {
        "access_token": result.session.access_token,
        "refresh_token": result.session.refresh_token,
        "user": result.user,
    }


# ---------------------------------------------------------------------------
# Stage 2 — Public route (no auth)
# ---------------------------------------------------------------------------
@app.get("/public/info")
def public_info():
    return {"message": "Welcome stranger! This info is public."}


# ---------------------------------------------------------------------------
# Stage 3 & 4 — Protected routes, guarded by the get_current_user dependency
# ---------------------------------------------------------------------------
@app.get("/protected/profile")
def protected_profile(user=Depends(get_current_user)):
    return {
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at,
    }


@app.get("/protected/dashboard")
def protected_dashboard(user=Depends(get_current_user)):
    """A second protected route proving the middleware is reusable
    without duplicating any auth logic."""
    return {
        "message": f"Welcome to your dashboard, {user.email}!",
        "id": user.id,
    }


# ---------------------------------------------------------------------------
# Stage 4 — Logout (protected)
# ---------------------------------------------------------------------------
@app.post("/auth/logout", status_code=204)
def logout(user=Depends(get_current_user)):
    try:
        supabase.auth.sign_out()
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return Response(status_code=204)


@app.get("/")
def root():
    return {"message": "Den Auth Login & Protect API is running.", "docs": "/docs"}
