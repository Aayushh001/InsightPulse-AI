
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.services.openai_service import openai_service


router = APIRouter(prefix="/api/v1/ai", tags=["AI"])


class AIQuestion(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Business analytics question"
    )


class AIResponse(BaseModel):
    answer: str
    demo_mode: bool


@router.post("/ask", response_model=AIResponse)
def ask_ai(payload: AIQuestion):
    try:
        answer = openai_service.ask(payload.question)

        return AIResponse(
            answer=answer,
            demo_mode=openai_service.is_demo_mode
        )

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
