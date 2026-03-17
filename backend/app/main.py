from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, assignments, tests, media, reports

app = FastAPI(title="RoadSense AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(assignments.router, prefix="/assignments", tags=["assignments"])
app.include_router(tests.router, prefix="/tests", tags=["tests"])
app.include_router(media.router, prefix="/media", tags=["media"])
app.include_router(reports.router, prefix="/reports", tags=["reports"])

@app.get("/")
def read_root():
    return {"message": "Welcome to RoadSense AI"}
