# Stage 7 (Optional) — AI Rematch

Placeholder for the optional "AI vs. Me" bonus stage.

## Suggested steps if you choose to do this bonus

1. In a fresh chat, write a prompt from memory (don't paste your own code)
   describing: FastAPI + Supabase auth, the 5 routes, status codes
   (400/401/201/204), a reusable middleware/dependency for token
   verification, and Swagger UI with a Bearer security scheme.

2. Save the AI-generated files here, or on a separate branch:
   ```bash
   git checkout -b ai-version
   ```

3. Run your Stage 3 and Stage 4 checkpoints against the AI's version
   (valid token → 200, tampered token → 401, missing header → 401).

4. Compare:
   ```bash
   git diff --no-index main.py ai-version/main.py
   ```

5. Answer in your README's "AI vs Me" section:
   - Did it correctly parse the `Bearer <token>` prefix, or did it forget
     to strip "Bearer " and break token verification?
   - Any security gaps — did it fail open (allow access) on a Supabase
     error instead of failing closed (deny access)?
   - What did your prompt leave ambiguous, and what did the AI assume?

This stage is optional — remove this file if you decide to skip it.
