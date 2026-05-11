from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, customers, purchases, loyalty, analytics, notifications
from .database import engine, Base
from loguru import logger

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Customer Loyalty Club API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(customers.router, prefix="/customers", tags=["Customers"])
app.include_router(purchases.router, prefix="/purchases", tags=["Purchases"])
app.include_router(loyalty.router, prefix="/loyalty", tags=["Loyalty"])
app.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
app.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])

@app.get("/")
def read_root():
    return {"message": "Customer Loyalty Club API"}

@app.on_event("startup")
async def startup_event():
    logger.info("Starting Customer Loyalty Club API")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down Customer Loyalty Club API")