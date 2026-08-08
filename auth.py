"""
auth.py
-------
This is the "guard" from Stage 4: a single reusable FastAPI dependency
that extracts the Bearer token from the Authorization header, verifies
it with Supabase, and either lets the request through (attaching the
verified user to the route) or raises 401.

Any protected route just adds:

    @app.get("/protected/whatever")
    def route(user = Depends(get_current_user)):
        ...

and gets full token verification for free — no repeated auth logic.
"""

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from supabase_client import supabase

# HTTPBearer is what makes the "Authorize" padlock button appear in
# Swagger UI (/docs) for any route that depends on it.
# auto_error=False so we control the exact status code + message when
# the header is missing (FastAPI's default would be 403, but the
# assignment spec requires 401 with a specific error body).
bearer_scheme = HTTPBearer(
    scheme_name="BearerAuth",
    description="Paste the access_token returned by POST /auth/login",
    auto_error=False,
)


def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)):
    """
    Dependency used by every protected route.

    - If the Authorization header is missing, malformed, or has no
      token -> 401 { "error": "Access token required" }
    - If a token IS present but Supabase rejects it (expired,
      tampered, invalid) -> 401 { "error": "Invalid or expired token" }
    - If valid -> returns the verified Supabase user object.
    """
    if credentials is None or not credentials.credentials:
        raise HTTPException(status_code=401, detail="Access token required")

    token = credentials.credentials

    try:
        response = supabase.auth.get_user(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = getattr(response, "user", None)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return user
