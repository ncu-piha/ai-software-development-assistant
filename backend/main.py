from fastapi import FastAPI
from routes.health import router as health_router
from routes.documentation import router as documentation_router

app = FastAPI(
    title="AI Software Development Assistant",
    version="1.0.0"
)

app.include_router(health_router)
app.include_router(documentation_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to AI Software Development Assistant"
    }