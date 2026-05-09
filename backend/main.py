from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from services.parser_service import ParserService
from services.gemini_service import GeminiService
from services.drive_service import DriveService
import os
from datetime import datetime

app = FastAPI()

# Max file size: 10MB
MAX_FILE_SIZE = 10 * 1024 * 1024

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services (lazy load drive_service to avoid auth loop on startup)
gemini_service = GeminiService()
_drive_service = None

def get_drive_service():
    global _drive_service
    if _drive_service is None:
        _drive_service = DriveService()
    return _drive_service

@app.get("/")
async def root():
    return {"message": "College AI Agent API is running"}

@app.post("/process-material")
async def process_material(
    course_name: str = Form(...),
    session_name: str = Form(...),
    file: UploadFile = File(...)
):
    try:
        # 1. Read file
        content_bytes = await file.read()

        # Validate file size
        if len(content_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File terlalu besar. Maksimal {MAX_FILE_SIZE // (1024*1024)}MB."
            )

        # 2. Parse text
        text_content = ParserService.parse_file(file.filename, content_bytes)

        # 3. Generate Mini Resume
        mini_resume = await gemini_service.generate_mini_resume(text_content)

        # 4. Setup GDrive Structure
        # Strip file extension from folder name
        file_base_name = os.path.splitext(file.filename)[0]
        date_str = datetime.now().strftime("%Y-%m-%d")
        session_folder_name = f"{session_name}_{file_base_name}_{date_str}"

        drive = get_drive_service()
        folder_id = drive.setup_course_structure(course_name, session_folder_name)

        # 5. Upload Original File
        drive.upload_file(file.filename, content_bytes, folder_id)

        # 6. Upload Mini Resume (as text file)
        resume_filename = f"Mini_Resume_{file_base_name}.txt"
        drive.upload_file(resume_filename, mini_resume.encode('utf-8'), folder_id, mime_type='text/plain')

        return {
            "status": "success",
            "mini_resume": mini_resume,
            "text_content": text_content,
            "folder_name": session_folder_name
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat(
    context: str = Form(...),
    query: str = Form(...)
):
    try:
        response = await gemini_service.chat_with_material(context, query)
        return {"response": response}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
