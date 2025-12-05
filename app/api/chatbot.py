from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from app.services.rafiq_assistant import RafiqAssistant
from app.core.logger import logger
from app.models.rafiq import RafiqChatResponse
from app.core.config import settings
from app.utils.extract_pdf import extract_pdf_content, extract_pdf_content_from_path
import os, uuid

router = APIRouter()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWLEDGE_DIR = os.path.join(BASE_DIR, "data", "knowledge")
os.makedirs(KNOWLEDGE_DIR, exist_ok=True)


@router.post("/chatbot/rafiq", response_model=RafiqChatResponse)
async def chat_with_rafiq(
    user_message: str = Form(..., description="User question or message for Rafiq-AI"),
    file: UploadFile = File(None, description="Optional file (PDF, txt, etc.) to be added to the knowledge base"),
    session_id: str = Form(None, description="Conversation/session id to preserve memory"),
    user_name: str = Form("mhamed", description="User id/name for audit/multi-user"),
    language: str = Form("fr", description="Preferred language: 'fr' or 'hassaniya'"),
    role: str = Form(None, description="Role of the user (visitor, admin, organizer, etc.)"),
):
    
    """
    Unified endpoint for Rafiq-AI:

    - If a `file` is provided:
        → it is saved automatically under data/knowledge/
        → its text is extracted (PDF/TXT) and passed as external_context to the LLM.
    - Then the LLM is called to answer `user_message`.
    """

    try:

        session_id = session_id or str(uuid.uuid4())
        assistant = RafiqAssistant()

        saved_file_path: str | None = None
        external_context: str | None = None 

        if file is not None:
            ext = os.path.splitext(file.filename or "")[1].lower()
            unique_name = f"{uuid.uuid4().hex}{ext}"
            saved_file_path = os.path.join(KNOWLEDGE_DIR, unique_name)

            file_bytes = await file.read()
            with open(saved_file_path, "wb") as f:
                f.write(file_bytes)


            all_text = extract_pdf_content(file_bytes)

            if all_text.strip():
                external_context = all_text
            else:
                logger.info("No text could be extracted from the uploaded file.")


            reply = assistant.chat(
                session_id=session_id,
                user_id=user_name,
                user_text=user_message,
                role=role,
                language=language,
                external_context=external_context,
            )

            return RafiqChatResponse(
                success=True,
                session_id=session_id,
                answer=reply,
                sources="TODO: add real sources later",
                uploaded_file=saved_file_path,
                language=language,
            )


        all_text = extract_pdf_content_from_path(settings.URL_DATA)
        reply = assistant.chat(
                session_id=session_id,
                user_id=user_name,
                user_text=user_message,
                role=role,
                language=language,
                external_context=all_text,
            )

        return RafiqChatResponse(
            success=True,
            session_id=session_id,
            answer=reply,
            sources="TODO: add real sources later",
            uploaded_file=saved_file_path,
            language=language,
        )

    except Exception as e:
        logger.exception(f"Rafiq-AI request failed: {e}")
        raise HTTPException(
            status_code=500,
            detail="Rafiq-AI encountered an error. Please try again.",
        )
