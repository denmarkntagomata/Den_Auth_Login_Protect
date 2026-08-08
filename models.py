"""
models.py
---------
Request body shapes for the auth routes.
"""

from pydantic import BaseModel


class AuthCredentials(BaseModel):
    """Body expected by both /auth/signup and /auth/login"""
    email: str
    password: str
