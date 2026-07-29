from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.requests import Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine
from app.routes.auth import auth_router
from app.services.auth_service import AuthService

app = FastAPI(
    title="E-Commerce API",
    description="API for E-Commerce platform",
    version="1.0.0"
)

app.include_router(auth_router, prefix="/api/v1/auth")

origins = [
    "http://localhost:4200",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    error_messages = []
    for error in exc.errors():
        error_messages.append({
            "location": error["loc"],
            "message": error["msg"],
            "type": error["type"]
        })
    return JSONResponse(status_code=400, content={"errors": error_messages})

@app.on_event("shutdown")
async def shutdown_event():
    await engine.dispose()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)