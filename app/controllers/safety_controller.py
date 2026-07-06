from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.schemas import EvaluateRequest, EvaluateResponse, EvaluateImageMetadata, EvaluateImageResponse
from app.services.evaluation_service import EvaluationService
import json

router = APIRouter(prefix="/api/v1/safety", tags=["Safety Analytics"])

@router.post("/evaluate", response_model=EvaluateResponse)
async def evaluate_contextual(
    request: EvaluateRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        service = EvaluationService(db)
        return await service.evaluate_food(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/evaluate-image", response_model=EvaluateImageResponse)
async def evaluate_visual(
    file: UploadFile = File(...),
    metadata: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    try:
        # Parse JSON string from Form
        metadata_dict = json.loads(metadata)
        metadata_obj = EvaluateImageMetadata(**metadata_dict)
        
        image_bytes = await file.read()
        
        service = EvaluationService(db)
        return await service.evaluate_image(image_bytes, metadata_obj)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON format in metadata field")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
