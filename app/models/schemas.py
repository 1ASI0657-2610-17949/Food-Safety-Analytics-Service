from pydantic import BaseModel
from typing import List, Optional

# --- Requests ---

class EvaluateItem(BaseModel):
    name: str
    type: str
    temperature: str

class EvaluateRequest(BaseModel):
    donation_id: str
    restaurant_name: str
    description: str
    preparation_time: str
    items: List[EvaluateItem]

class EvaluateImageMetadata(BaseModel):
    donation_id: str
    assessment_type: str
    container_type: str
    declared_freshness_hours: str

# --- Responses (Structured Outputs for Gemini) ---

class TransportDirectives(BaseModel):
    max_transit_time_minutes: int
    packaging_instructions: str
    critical_temperature_warning: str

class EvaluateResponse(BaseModel):
    donation_id: str
    is_approved: bool
    verdict: str
    reason: str
    action_required: str
    transport_directives: TransportDirectives

class VisualAnalysis(BaseModel):
    apparent_state: str
    packaging_evaluation: str
    detected_anomalies: str

class ScoreBreakdown(BaseModel):
    hygiene_points: int
    packaging_points: int
    freshness_match_points: int

class EvaluateImageResponse(BaseModel):
    donation_id: str
    meets_minimum_criteria: bool
    safety_score: int
    verdict_details: str
    visual_analysis: VisualAnalysis
    score_breakdown: ScoreBreakdown
