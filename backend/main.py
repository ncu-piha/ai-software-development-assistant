from fastapi import FastAPI
from routes.health import router as health_router

app = FastAPI(
    title="AI Software Development Assistant",
    version="1.0.0"
)

app.include_router(health_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to AI Software Development Assistant"
    }