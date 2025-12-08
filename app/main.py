from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth


app = FastAPI(
    title="Authentication API",
    description="User Authentication with JWT and GitHub OAuth",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"message": "Authentication API is running", "status": "healthy"}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}
