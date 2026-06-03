from contextlib import asynccontextmanager

from fastapi import FastAPI

import app.database as db
from app.routes.todos import router


@asynccontextmanager
async def lifespan(application: FastAPI):
    db.create_table()
    yield


app = FastAPI(title="Todo API", lifespan=lifespan)
app.include_router(router)
