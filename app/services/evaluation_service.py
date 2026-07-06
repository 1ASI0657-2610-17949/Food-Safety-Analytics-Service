from sqlalchemy.ext.asyncio import AsyncSession
from app.models.schemas import EvaluateRequest, EvaluateResponse, EvaluateImageMetadata, EvaluateImageResponse
from app.repositories.evaluation_repository import EvaluationRepository
from app.services.ai_service import AIService

class EvaluationService:
    def __init__(self, db: AsyncSession):
        self.repo = EvaluationRepository(db)

    async def evaluate_food(self, request_data: EvaluateRequest) -> EvaluateResponse:
        # Get AI prediction
        ai_result: EvaluateResponse = await AIService.evaluate_text(request_data)
        
        # Log to Database
        await self.repo.create_log(
            donation_id=request_data.donation_id,
            endpoint_type="evaluate",
            request_payload=request_data.dict(),
            ai_response=ai_result.dict()
        )
        
        return ai_result

    async def evaluate_image(self, image_bytes: bytes, metadata: EvaluateImageMetadata) -> EvaluateImageResponse:
        # Get AI prediction
        ai_result: EvaluateImageResponse = await AIService.evaluate_image(image_bytes, metadata)
        
        # Business Logic: Override meets_minimum_criteria based on safety_score
        if ai_result.safety_score >= 70:
            ai_result.meets_minimum_criteria = True
        else:
            ai_result.meets_minimum_criteria = False
            
        # Log to Database
        await self.repo.create_log(
            donation_id=metadata.donation_id,
            endpoint_type="evaluate-image",
            request_payload=metadata.dict(), # We omit the image bytes in the log payload for simplicity and size
            ai_response=ai_result.dict()
        )
        
        return ai_result
