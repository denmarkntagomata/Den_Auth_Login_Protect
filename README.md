# Den Auth Login & Protect API

**FlyRank AI Internship — Backend AI Engineering Track**
**Assignment:** W4 · A1 — Auth: Login & Protect (BE-03)
**Author:** Denmark Tagomata

A FastAPI backend secured with **Supabase Auth**. Users can sign up, log
in, and log out, and specific routes are protected behind a reusable
Bearer-token verification dependency — the same "guard at the door"
pattern used by real production APIs.

## What this project is

Before this assignment, the CRUD API from Week 2/3 was wide open — anyone
who knew the URL could read or write data. This project introduces the
**trust triangle**:

```
Client -> Supabase (signup / login)  -> issues a JWT (Access Token)
Client -> This server, Authorization: Bearer <JWT>
This server -> Supabase (verifies the JWT) -> opens the protected door
```

Supabase acts as the **Identity Provider (IdP)** — it owns user accounts,
password hashing, and JWT issuance, so this server never touches raw
passwords or writes its own cryptography.

---

## Project structure

```
Den_Auth_Login_Protect/
├── main.py             # All routes: signup, login, logout, public, protected
├── auth.py               # Reusable get_current_user dependency (the "guard")
├── supabase_client.py      # Shared Supabase client, built from config.py
├── config.py                 # Loads SUPABASE_URL / SUPABASE_KEY / PORT from .env
├── models.py                   # Pydantic request body for signup/login
├── requirements.txt              # fastapi, uvicorn, supabase, python-dotenv
├── .env.example                    # Placeholder env vars (safe to commit)
├── .gitignore                        # Excludes the REAL .env (never commit secrets)
├── README.md                           # This file
└── ai-version/NOTES.md                   # Optional Stage 7 "AI Rematch" template
```

---

## Environment variable setup

1. Create a free project at [supabase.com](https://supabase.com).
2. In your Supabase dashboard, go to **Project Settings → API** and copy
   the **Project URL** and the **anon (public) key** — never use the
   `service_role` key in this app, it bypasses all security.
3. Go to **Authentication → Sign In / Providers → Email** and turn off
   **"Confirm email"** so accounts you create during testing can log in
   immediately without clicking a verification link.
4. Copy `.env.example` to a new file called `.env`:
   ```bash
   cp .env.example .env
   ```
5. Fill in your real values:
   ```
   SUPABASE_URL=https://your-project-ref.supabase.co
   SUPABASE_KEY=your_anon_key_here
   PORT=8000
   ```

`.env` is already listed in `.gitignore` — it will never be pushed to
GitHub. Only the placeholder `.env.example` gets committed.

---

## How to run it

```bash
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open **http://127.0.0.1:8000/docs** for the interactive Swagger UI. You
should see `Server running and connected to Supabase` printed in the
terminal on startup.

---

## API reference

| Method | Endpoint                | Auth required? | Description                                  | Success | Errors   |
|--------|--------------------------|:---------------:|------------------------------------------------|---------|----------|
| POST   | `/auth/signup`            | ❌ No            | Create a new Supabase user account              | 201     | 400      |
| POST   | `/auth/login`               | ❌ No            | Log in, receive `access_token` + `refresh_token` | 200     | 400, 401 |
| POST   | `/auth/logout`               | ✅ Yes           | End the current session                           | 204     | 401      |
| GET    | `/public/info`                 | ❌ No            | Public, unprotected data                            | 200     | —        |
| GET    | `/protected/profile`             | ✅ Yes           | Return the verified user's id/email/created_at        | 200     | 401      |
| GET    | `/protected/dashboard`             | ✅ Yes           | Second protected route, proves the guard is reusable    | 200     | 401      |

### Using the Swagger "Authorize" button

1. Call `POST /auth/login` with a real email/password from `/docs`, and
   copy the `access_token` from the response.
2. Click the padlock **Authorize** button at the top of `/docs`.
3. Paste the token (no need to type `Bearer ` — Swagger adds that for you).
4. Now "Try it out" on `/protected/profile` or `/protected/dashboard`
   works directly from the browser.

> 📸 **Screenshot placeholder:** add your Swagger UI screenshot here
> showing the lock icons on the protected routes, e.g.
> `![Swagger UI with bearer auth](./screenshots/swagger-auth.png)`

---

## How the guard (middleware) works

`auth.py` defines a single dependency, `get_current_user`, used by every
protected route:

```python
@app.get("/protected/profile")
def protected_profile(user=Depends(get_current_user)):
    ...
```

- **No `Authorization` header, or empty token** → `401 {"error": "Access token required"}`
- **Token present but Supabase rejects it** (expired, tampered, garbage) → `401 {"error": "Invalid or expired token"}`
- **Token valid** → the route receives the verified Supabase `user` object

Because the logic lives in one place, adding a third protected route later
is a one-line change — no copy-pasted auth checks.

---

## Checkpoints verified

- ✅ `GET /public/info` returns `200` with no auth
- ✅ `GET /protected/profile` and `/protected/dashboard` return `401 {"error": "Access token required"}` with no token
- ✅ An invalid/garbage token returns `401 {"error": "Invalid or expired token"}`
- ✅ Empty email/password on signup or login returns `400`
- ✅ `POST /auth/logout` without a token returns `401` (it's a protected route)
- ✅ Swagger `/docs` shows a lock icon and a working "Authorize" flow (`BearerAuth` security scheme wired to both protected routes)

> **Note:** signup, login, and logout against a *real* Supabase project
> need actual credentials in `.env` to test end-to-end — those checkpoints
> were verified structurally (correct status codes for missing input) and
> should be re-confirmed against your live Supabase project before final
> submission.

---

## A note on `/auth/logout` in this simplified version

This project uses one shared Supabase client for the whole server, so
`supabase.auth.sign_out()` signs out that client's locally-stored
session rather than targeting a specific user by their token. That's
fine for demonstrating the auth flow in this assignment, but a
production multi-user server would instead use Supabase's admin API
(with the `service_role` key, server-side only) to revoke a specific
user's session by ID rather than relying on client-side session state.

---

## Tech stack

- **Language:** Python 3.12
- **Framework:** FastAPI
- **Identity Provider:** Supabase Auth
- **Server:** Uvicorn
- **Docs:** Auto-generated Swagger UI at `/docs` with Bearer auth configured
