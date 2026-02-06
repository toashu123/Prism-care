"""
Enhanced Report Analyzer Module
Uses Google Gemini Vision to analyze medical reports with dual explanations
- Patient explanation: Layman's terms
- Doctor explanation: Medical terminology
"""
import os
import json
import google.generativeai as genai
from typing import Dict, Any, Tuple
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
LLM_MODEL = os.getenv('LLM_MODEL', 'gemini-2.5-flash')

# Configure Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


def analyze_report_image(image_path: str) -> Dict[str, Any]:
    """
    Analyze a medical report image using Gemini Vision
    
    Args:
        image_path: Path to the image file
        
    Returns:
        Dictionary containing extracted data
    """
    if not GEMINI_API_KEY:
        return {"error": "LLM API key not configured"}
        
    try:
        # Use latest model - gemini-2.5-flash supports vision
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Load image via Pillow (standard for vision)
        try:
            from PIL import Image
            img = Image.open(image_path)
        except ImportError:
            return {"error": "Pillow library not installed. Run: pip install Pillow"}
            
        prompt = """
        You are an expert medical AI assistant. 
        Analyze this medical report, prescription, or lab result image.
        
        EXTRACT the following information in strict JSON format:
        {
          "patient_name": "Name of patient if visible (or 'Unknown')",
          "date": "Date of report (YYYY-MM-DD or 'Unknown')",
          "doctor_name": "Doctor/Hospital name (or 'Unknown')",
          "medications": [
            {
              "medicine": "Name of drug",
              "dosage": "Strength/Amount (e.g. 500mg)",
              "frequency": "How often (e.g. Twice daily)",
              "duration": "How long (e.g. 5 days)"
            }
          ],
          "diagnosis": "Condition or diagnosis mentioned",
          "notes": "Any other important instructions"
        }
        
        If the image is not medical, return {"error": "Not a valid medical document"}.
        RETURN ONLY RAW JSON. NO MARKDOWN.
        """
        
        response = model.generate_content([prompt, img])
        response_text = response.text.strip()
        
        # Clean up JSON markdown if present
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
            
        return json.loads(response_text)
        
    except Exception as e:
        print(f"Error analyzing report: {e}")
        return {
            "error": str(e),
            "raw_response": "Failed to process image"
        }


def generate_dual_explanations(extracted_data: Dict) -> Tuple[str, str]:
    """
    Generate two versions of the report explanation:
    1. Patient explanation (layman's terms)
    2. Doctor explanation (medical terminology)
    
    Args:
        extracted_data: The extracted medical data from the report
        
    Returns:
        Tuple of (patient_explanation, doctor_explanation)
    """
    if not GEMINI_API_KEY:
        return ("AI explanation unavailable", "AI explanation unavailable")
    
    try:
        # Use gemini-2.5-flash for text generation
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Convert extracted data to readable format
        data_summary = json.dumps(extracted_data, indent=2)
        
        # Generate patient explanation (layman's terms)
        patient_prompt = f"""
        You are a friendly healthcare assistant explaining medical information to a patient.
        
        Based on this medical report data:
        {data_summary}
        
        Write a SHORT, SIMPLE explanation (2-3 sentences) that:
        - Uses everyday language (avoid medical jargon)
        - Explains what the medications are for in simple terms
        - Reassures the patient
        - Is warm and friendly
        
        Example: "Your doctor has prescribed Metformin to help manage your blood sugar levels. This is a common medication for diabetes that helps your body use insulin better. Take it with meals as directed."
        
        Write ONLY the explanation, no extra text.
        """
        
        patient_response = model.generate_content(patient_prompt)
        patient_explanation = patient_response.text.strip()
        
        # Generate doctor explanation (medical terminology)
        doctor_prompt = f"""
        You are a medical AI assistant providing clinical information to a healthcare professional.
        
        Based on this medical report data:
        {data_summary}
        
        Write a CONCISE clinical summary (2-3 sentences) that:
        - Uses proper medical terminology
        - Highlights key clinical considerations
        - Mentions drug interactions or contraindications if relevant
        - Is professional and precise
        
        Example: "Patient prescribed Metformin 500mg BID for T2DM management. Monitor renal function and consider lactic acidosis risk. Advise patient on GI side effects and gradual dose titration protocol."
        
        Write ONLY the clinical summary, no extra text.
        """
        
        doctor_response = model.generate_content(doctor_prompt)
        doctor_explanation = doctor_response.text.strip()
        
        return (patient_explanation, doctor_explanation)
        
    except Exception as e:
        print(f"Error generating explanations: {e}")
        fallback_patient = "Your doctor has prescribed medications based on your health needs. Please follow the dosage instructions carefully."
        fallback_doctor = f"Prescription analysis: {len(extracted_data.get('medications', []))} medications prescribed. Review for potential interactions."
        return (fallback_patient, fallback_doctor)


if __name__ == "__main__":
    print("Run this module from app.py or meaningful context.")
