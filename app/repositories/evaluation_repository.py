from sqlalchemy.ext.asyncio import AsyncSession
from app.models.domain import EvaluationLog

class EvaluationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_log(self, donation_id: str, endpoint_type: str, request_payload: dict, ai_response: dict) -> EvaluationLog:
        new_log = EvaluationLog(
            donation_id=donation_id,
            endpoint_type=endpoint_type,
            request_payload=request_payload,
            ai_response=ai_response
        )
        self.db.add(new_log)
        await self.db.commit()
        await self.db.refresh(new_log)
        return new_log
