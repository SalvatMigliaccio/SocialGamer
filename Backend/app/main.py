# app/main.py

import logging

from fastapi import FastAPI
from app.routes import games, user, auth, review
from app.core.exception_handlers import register_exception_handlers

logging.basicConfig(level=logging.INFO)

# Lo schema del database è gestito da Alembic (vedi alembic/ e `alembic upgrade head`
# nel comando di avvio del container), non più da Base.metadata.create_all.

app = FastAPI(title="SocialGamer API")
register_exception_handlers(app)

app.include_router(games.router, tags=["Games"])
app.include_router(user.router, tags=["Users"])
app.include_router(auth.router, tags=["Authentication"])
app.include_router(review.router, tags=["Reviews"])