from __future__ import annotations

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .db import Base, engine
from .routers import classification, groups, matches, seed, simulation, teams


app = FastAPI(
    title="API funcional de simulación Mundial 2026",
    version="1.1.0",
    description="CRUD, simulación y clasificación para la fase de grupos del Mundial 2026.",
)



@app.exception_handler(HTTPException)
def http_exception_handler(_: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.exception_handler(RequestValidationError)
def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"error": "Validacion fallida", "details": exc.errors()})


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root() -> dict[str, str]:
    return {"message": "SimMundial2026 API is running"}


app.include_router(teams.router)
app.include_router(groups.router)
app.include_router(matches.router)
app.include_router(simulation.router)
app.include_router(classification.router)
app.include_router(seed.router)
