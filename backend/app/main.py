from fastapi import FastAPI
from backend.app.routes import scrape


app = FastAPI(title="SpotDrop Backend")

app.include_router(scrape.router)


@app.get("/")
def root():
    return {"message": "Welcome to the SpotDrop API"}