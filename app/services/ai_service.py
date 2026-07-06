import os
import json
from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO
from app.models.schemas import EvaluateResponse, EvaluateImageResponse, EvaluateRequest, EvaluateImageMetadata

# Initialize GenAI Client
API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY and API_KEY != "YOUR_GEMINI_API_KEY_HERE" else None

class AIService:
    @staticmethod
    async def evaluate_text(request_data: EvaluateRequest) -> EvaluateResponse:
        if not client:
            raise ValueError("Gemini API Key is not configured properly.")

        prompt = f"""
        Act as a strict food safety expert. Evaluate if the following food surplus is safe to be donated 
        and reheated considering a maximum 7-hour transit/handling window.
        
        Restaurant: {request_data.restaurant_name}
        Description: {request_data.description}
        Preparation Time: {request_data.preparation_time}
        Items: {json.dumps([item.dict() for item in request_data.items])}
        
        Analyze microbiological risk based on ingredients, type, and current temperature. 
        Provide a structured response.
        """

        # We must use gemini-2.5-flash as requested
        response = await client.aio.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=EvaluateResponse,
            ),
        )
        
        # Pydantic parsing
        return EvaluateResponse.parse_raw(response.text)

    @staticmethod
    async def evaluate_image(image_bytes: bytes, metadata: EvaluateImageMetadata) -> EvaluateImageResponse:
        if not client:
            raise ValueError("Gemini API Key is not configured properly.")

        image = Image.open(BytesIO(image_bytes))

        prompt = f"""
        Act as a strict food safety inspector. Evaluate this food image and the provided metadata 
        to determine its hygiene state and packaging integrity.
        
        Metadata:
        Assessment Type: {metadata.assessment_type}
        Container Type: {metadata.container_type}
        Declared Freshness (Hours): {metadata.declared_freshness_hours}
        
        Calculate a hygiene and packaging score (0-100). The total safety_score should be the sum of 
        hygiene_points, packaging_points, and freshness_match_points out of 100.
        Determine if it meets minimum criteria based on visual anomalies and packaging state.
        Provide a structured response.
        """

        response = await client.aio.models.generate_content(
            model='gemini-2.5-flash',
            contents=[prompt, image],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=EvaluateImageResponse,
            ),
        )

        return EvaluateImageResponse.parse_raw(response.text)
