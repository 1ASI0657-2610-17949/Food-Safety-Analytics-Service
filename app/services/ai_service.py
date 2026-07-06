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

def flatten_pydantic_schema(model_class):
    """
    Flattens a Pydantic model schema to remove $defs and $ref, 
    making it compatible with Gemini API's JSON schema requirements.
    """
    schema = model_class.model_json_schema()
    
    def resolve_refs(node):
        if isinstance(node, dict):
            if "$ref" in node:
                ref_path = node["$ref"]
                def_name = ref_path.split("/")[-1]
                resolved = schema.get("$defs", {}).get(def_name, {})
                return resolve_refs(resolved)
            return {k: resolve_refs(v) for k, v in node.items() if k not in ("$defs", "title", "description")}
        elif isinstance(node, list):
            return [resolve_refs(item) for item in node]
        return node
        
    resolved = resolve_refs(schema)
    
    def format_for_gemini(node):
        if isinstance(node, dict):
            new_node = {}
            for k, v in node.items():
                if k == "type" and isinstance(v, str):
                    new_node[k] = v.upper()
                else:
                    new_node[k] = format_for_gemini(v)
            return new_node
        elif isinstance(node, list):
            return [format_for_gemini(item) for item in node]
        return node
        
    return format_for_gemini(resolved)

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
                response_schema=flatten_pydantic_schema(EvaluateResponse),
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
                response_schema=flatten_pydantic_schema(EvaluateImageResponse),
            ),
        )

        return EvaluateImageResponse.parse_raw(response.text)
