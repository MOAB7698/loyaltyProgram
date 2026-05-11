#!/bin/bash
# Run migrations
alembic upgrade head

# Seed data
python seed.py

# Start the server
uvicorn main:app --host 0.0.0.0 --port 8000