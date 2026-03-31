from fastapi import FastAPI
from app.routes import router

app = FastAPI(
    title="FastAPI CI/CD Demo",
    description="A sample FastAPI app for CI/CD with Jenkins and Kubernetes",
    version="1.0.0"
)

app.include_router(router)


@app.get("/")
def root():
    return {"message": "FastAPI CI/CD App is running!", "status": "healthy"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
