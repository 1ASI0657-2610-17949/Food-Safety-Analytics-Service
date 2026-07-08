from sqlalchemy import Column, Integer, String, DateTime, JSON
from sqlalchemy.sql import func
from app.core.database import Base

class EvaluationLog(Base):
    __tablename__ = "evaluation_logs"
    __table_args__ = {"schema": "food_safety"}

    id = Column(Integer, primary_key=True, index=True)
    donation_id = Column(String, index=True, nullable=False)
    endpoint_type = Column(String, nullable=False) # 'evaluate' or 'evaluate-image'
    request_payload = Column(JSON, nullable=False)
    ai_response = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
