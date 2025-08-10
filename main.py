import os
from fastapi import FastAPI, File, UploadFile, Depends
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, UploadedFile

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.post("/upload/")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # Save to database
    uploaded = UploadedFile(filename=file.filename)
    db.add(uploaded)
    db.commit()
    db.refresh(uploaded)

    return {"message": "File uploaded successfully", "file_id": uploaded.id}
