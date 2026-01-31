from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import warnings

from app.core.config import settings
from app.core.database import engine, Base

# Suppress warnings for clean logs
warnings.filterwarnings("ignore", category=UserWarning, module="vertexai")
warnings.filterwarnings("ignore", message=".*Flash attention 2.*")

# Import models so SQLAlchemy sees them
from app.models import user, accessibility, history

# Create FastAPI app FIRST
app = FastAPI(title=settings.PROJECT_NAME)

# -------------------------
# CORS CONFIG (MUST BE HERE)
# -------------------------
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",  # Vite default
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost",
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------
# DATABASE INIT (SAFE)
# -------------------------
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    print("DB not ready, skipping table creation:", e)

# -------------------------
# RATE LIMITING
# -------------------------
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from app.core.ratelimit import limiter

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# -------------------------
# ROUTES
# -------------------------
from app.routes import auth, chat, blind, learn, user
from app.routers import exam

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(user.router, prefix="/api", tags=["user"])
app.include_router(blind.router, prefix="/api", tags=["blind"])
app.include_router(learn.router, prefix="/api", tags=["learn"])
app.include_router(exam.router, prefix="/api/exam", tags=["exam"])
# The original file had: app.include_router(exam.router, prefix="/api/exams", tags=["Exams"])
# The requested change had a malformed line and then a duplicate exam router include.
# I'm interpreting the intent to replace the old exam router include with the new one,
# and keep the learn router include as it was not explicitly removed or replaced correctly.

# -------------------------
# HEALTH & ROOT
# -------------------------
@app.get("/")
def read_root():
    return {"message": "Welcome to DrishtiKosh Backend"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
