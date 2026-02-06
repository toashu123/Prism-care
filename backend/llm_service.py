"""
LLM Service for PrismCare
Handles all interactions with Google Gemini API for drug interaction analysis
Provides patient-friendly and doctor-technical explanations
"""

import os
from typing import Dict, Optional
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    print("⚠️  google-generativeai not installed. Run: pip install google-generativeai python-dotenv")

# Configuration
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
USE_LLM = os.getenv('USE_LLM', 'false').lower() == 'true'
LLM_MODEL = os.getenv('LLM_MODEL', 'gemini-2.0-flash-exp')

# Initialize Gemini
if GEMINI_AVAILABLE and GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(LLM_MODEL)
    print(f"✅ Gemini API initialized with model: {LLM_MODEL}")
else:
    model = None
    if USE_LLM:
        print("⚠️  LLM enabled but API key not found. Set GEMINI_API_KEY in .env file")

# Simple cache to avoid redundant API calls
_explanation_cache = {}


def is_llm_available() -> bool:
    """Check if LLM service is available and configured"""
    return GEMINI_AVAILABLE and model is not None and GEMINI_API_KEY != ''


def enhance_patient_explanation(
    drug1: str,
    drug2: str,
    technical_explanation: str,
    severity: str = "Moderate"
) -> str:
    """
    Convert technical medical explanation to patient-friendly language
    
    Args:
        drug1: First drug name
        drug2: Second drug name
        technical_explanation: Technical explanation from DrugBank
        severity: Risk severity (High/Moderate/Low)
    
    Returns:
        Simplified patient-friendly explanation
    """
    if not is_llm_available():
        return technical_explanation
    
    # Check cache
    cache_key = f"patient_{drug1}_{drug2}"
    if cache_key in _explanation_cache:
        return _explanation_cache[cache_key]
    
    prompt = f"""You are a compassionate healthcare communicator explaining drug interactions to patients.

TASK: Simplify the following drug interaction explanation for a patient with no medical background.

DRUGS: {drug1} and {drug2}
SEVERITY: {severity}
TECHNICAL EXPLANATION: {technical_explanation}

REQUIREMENTS:
1. Use simple, everyday language (8th-grade reading level)
2. Avoid medical jargon - if you must use a medical term, explain it immediately
3. Focus on what the patient should DO and WATCH FOR
4. Be clear about the risk level without causing panic
5. Keep it under 100 words
6. Use "you" and "your" to make it personal

PATIENT-FRIENDLY EXPLANATION:"""

    try:
        response = model.generate_content(prompt)
        explanation = response.text.strip()
        
        # Cache the result
        _explanation_cache[cache_key] = explanation
        
        return explanation
    except Exception as e:
        print(f"⚠️  LLM error (patient explanation): {e}")
        return technical_explanation


def enhance_doctor_explanation(
    drug1: str,
    drug2: str,
    technical_explanation: str,
    severity: str = "Moderate",
    patient_age: Optional[int] = None,
    patient_conditions: Optional[list] = None
) -> str:
    """
    Enhance technical explanation with clinical depth for doctors
    
    Args:
        drug1: First drug name
        drug2: Second drug name
        technical_explanation: Base explanation from DrugBank
        severity: Risk severity
        patient_age: Optional patient age for context
        patient_conditions: Optional list of patient conditions
    
    Returns:
        Enhanced clinical explanation with recommendations
    """
    if not is_llm_available():
        return technical_explanation
    
    # Check cache
    cache_key = f"doctor_{drug1}_{drug2}_{severity}"
    if cache_key in _explanation_cache:
        return _explanation_cache[cache_key]
    
    patient_context = ""
    if patient_age:
        patient_context += f"\nPatient Age: {patient_age}"
    if patient_conditions:
        patient_context += f"\nPatient Conditions: {', '.join(patient_conditions)}"
    
    prompt = f"""You are a clinical pharmacologist providing drug interaction analysis to a physician.

TASK: Enhance the following drug interaction explanation with clinical depth and actionable recommendations.

DRUGS: {drug1} and {drug2}
SEVERITY: {severity}
BASE EXPLANATION: {technical_explanation}{patient_context}

PROVIDE A COMPREHENSIVE CLINICAL ANALYSIS INCLUDING:

1. **Pharmacological Mechanism**: 
   - Specific enzyme pathways (CYP450, P-glycoprotein, etc.)
   - Receptor interactions or pharmacodynamic effects
   - Pharmacokinetic alterations (absorption, distribution, metabolism, excretion)

2. **Clinical Significance**:
   - Quantify risk increase (e.g., "2-3x increased bleeding risk")
   - Time course of interaction onset
   - Reversibility

3. **Monitoring Parameters**:
   - Specific labs to order (INR, renal function, drug levels, etc.)
   - Frequency of monitoring
   - Warning signs to educate patient about

4. **Evidence-Based Recommendations**:
   - Alternative medications to consider
   - Dose adjustments if combination unavoidable
   - Contraindications (absolute vs relative)

5. **Clinical Guidelines**:
   - Reference relevant guidelines (FDA, AHA, ACC, Endocrine Society, etc.)
   - Evidence level (A/B/C)

Keep response concise but comprehensive (200-250 words). Use medical terminology appropriately.

CLINICAL ANALYSIS:"""

    try:
        response = model.generate_content(prompt)
        explanation = response.text.strip()
        
        # Cache the result
        _explanation_cache[cache_key] = explanation
        
        return explanation
    except Exception as e:
        print(f"⚠️  LLM error (doctor explanation): {e}")
        return technical_explanation


def detect_unknown_interaction(
    drug1: str,
    drug2: str,
    medication_history: Optional[list] = None
) -> Dict:
    """
    Use LLM to analyze potential interaction when not found in database
    This is a FALLBACK mechanism with lower confidence
    
    Args:
        drug1: First drug name
        drug2: Second drug name
        medication_history: Optional list of other medications
    
    Returns:
        Dictionary with interaction analysis
    """
    if not is_llm_available():
        return {
            "status": "Safe",
            "confidence": 0.5,
            "patient_explanation": f"No known interaction found between {drug1} and {drug2} in our database. However, please consult your doctor.",
            "doctor_explanation": f"No documented interaction between {drug1} and {drug2} in DrugBank. Clinical judgment advised.",
            "source": "PrismCare Database",
            "llm_used": False
        }
    
    med_context = ""
    if medication_history:
        med_context = f"\nOther medications: {', '.join(medication_history)}"
    
    prompt = f"""You are a clinical pharmacologist analyzing a potential drug-drug interaction.

DRUGS TO ANALYZE: {drug1} and {drug2}{med_context}

TASK: Determine if there is a clinically significant interaction between these drugs.

PROVIDE YOUR ANALYSIS IN THIS EXACT JSON FORMAT:
{{
    "interaction_exists": true/false,
    "severity": "High/Moderate/Low/None",
    "confidence": 0.0-1.0,
    "mechanism": "Brief description of pharmacological mechanism",
    "patient_explanation": "Simple explanation for patient (50-80 words)",
    "doctor_explanation": "Clinical explanation with mechanism and recommendations (100-150 words)",
    "recommendations": ["Recommendation 1", "Recommendation 2"],
    "monitoring": ["What to monitor"],
    "alternatives": ["Alternative medications if applicable"]
}}

IMPORTANT:
- Be conservative: if uncertain, suggest caution
- Base analysis on known pharmacology
- Clearly state if this is theoretical vs documented
- Include confidence score (0.0 = very uncertain, 1.0 = very certain)

JSON RESPONSE:"""

    try:
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Extract JSON from response (handle markdown code blocks)
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        analysis = json.loads(response_text)
        
        # Convert to PrismCare format
        if analysis.get('interaction_exists', False):
            return {
                "status": "Risky",
                "risk_level": analysis.get('severity', 'Moderate'),
                "patient_explanation": analysis.get('patient_explanation', ''),
                "doctor_explanation": analysis.get('doctor_explanation', ''),
                "source": "AI Analysis (Gemini LLM)",
                "confidence": analysis.get('confidence', 0.6),
                "mechanism": analysis.get('mechanism', ''),
                "recommendations": analysis.get('recommendations', []),
                "monitoring": analysis.get('monitoring', []),
                "alternatives": analysis.get('alternatives', []),
                "llm_used": True,
                "warning": "⚠️ AI-predicted interaction. Not from verified database. Clinical judgment required."
            }
        else:
            return {
                "status": "Safe",
                "patient_explanation": f"Based on AI analysis, {drug1} and {drug2} appear safe to take together. However, always consult your doctor.",
                "doctor_explanation": analysis.get('doctor_explanation', f"No significant interaction predicted between {drug1} and {drug2} based on known pharmacology."),
                "source": "AI Analysis (Gemini LLM)",
                "confidence": analysis.get('confidence', 0.7),
                "llm_used": True,
                "note": "AI-predicted safety. Not from verified database."
            }
            
    except json.JSONDecodeError as e:
        print(f"⚠️  LLM returned invalid JSON: {e}")
        print(f"Response: {response_text[:200]}")
        return {
            "status": "Unknown",
            "confidence": 0.3,
            "patient_explanation": f"Unable to analyze interaction between {drug1} and {drug2}. Please consult your doctor.",
            "doctor_explanation": f"Interaction analysis unavailable. Clinical judgment required for {drug1} and {drug2} combination.",
            "source": "PrismCare",
            "llm_used": False,
            "error": "LLM analysis failed"
        }
    except Exception as e:
        print(f"⚠️  LLM error (unknown interaction): {e}")
        return {
            "status": "Unknown",
            "confidence": 0.3,
            "patient_explanation": f"Unable to analyze interaction. Please consult your doctor.",
            "doctor_explanation": f"Interaction analysis unavailable. Clinical judgment required.",
            "source": "PrismCare",
            "llm_used": False,
            "error": str(e)
        }


def generate_recommendations(
    interaction_data: Dict,
    patient_age: Optional[int] = None,
    patient_gender: Optional[str] = None
) -> list:
    """
    Generate personalized safety recommendations
    
    Args:
        interaction_data: Interaction analysis data
        patient_age: Optional patient age
        patient_gender: Optional patient gender
    
    Returns:
        List of personalized recommendations
    """
    if not is_llm_available():
        return [
            "Consult your doctor before taking these medications together",
            "Monitor for any unusual symptoms",
            "Keep a record of all medications you're taking"
        ]
    
    patient_context = ""
    if patient_age:
        patient_context += f"Patient age: {patient_age}. "
    if patient_gender:
        patient_context += f"Gender: {patient_gender}. "
    
    prompt = f"""Generate 3-5 specific, actionable safety recommendations for a patient.

INTERACTION: {interaction_data.get('patient_explanation', '')}
SEVERITY: {interaction_data.get('risk_level', 'Moderate')}
{patient_context}

REQUIREMENTS:
- Each recommendation should be specific and actionable
- Use simple language
- Focus on what patient should DO
- Include monitoring advice
- Keep each recommendation to 1 sentence

Return as a JSON array of strings.

RECOMMENDATIONS:"""

    try:
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Extract JSON
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        recommendations = json.loads(response_text)
        return recommendations if isinstance(recommendations, list) else []
        
    except Exception as e:
        print(f"⚠️  LLM error (recommendations): {e}")
        return [
            "Consult your doctor before combining these medications",
            "Monitor for any unusual symptoms",
            "Keep a complete list of all your medications"
        ]


def generate_prescription_explanation(
    medicine: str,
    dosage: str,
    frequency: str,
    duration: str,
    doctor_reasoning: str,
    validation_result: Dict
) -> str:
    """
    Convert doctor's clinical reasoning to patient-friendly prescription explanation
    
    Args:
        medicine: Medicine name
        dosage: Dosage amount
        frequency: How often to take
        duration: How long to take
        doctor_reasoning: Doctor's clinical notes
        validation_result: AI validation result
    
    Returns:
        Patient-friendly explanation in layman's terms
    """
    if not is_llm_available():
        # Fallback if LLM not available
        safety_note = ""
        if validation_result.get('status') == 'Risky':
            safety_note = f" Your doctor has carefully considered the potential interaction and determined this medicine is appropriate for you. {validation_result.get('patient_explanation', '')}"
        
        return f"Your doctor has prescribed {medicine} ({dosage}) to be taken {frequency} for {duration}.{safety_note} Please follow the dosage instructions carefully."
    
    prompt = f"""You are a compassionate healthcare communicator explaining a doctor's prescription to a patient.

PRESCRIPTION DETAILS:
- Medicine: {medicine}
- Dosage: {dosage}
- Frequency: {frequency}
- Duration: {duration}

DOCTOR'S CLINICAL REASONING (in medical terminology):
{doctor_reasoning}

SAFETY VALIDATION:
- Status: {validation_result.get('status', 'Unknown')}
- Risk Level: {validation_result.get('risk_level', 'N/A')}

TASK: Create a warm, reassuring explanation for the patient that:

1. Explains WHY the doctor prescribed this medicine (in simple terms)
2. Tells them HOW to take it clearly
3. Mentions what to EXPECT (benefits)
4. If there's a safety concern, explain it WITHOUT causing panic
5. Reassures them their doctor has considered their safety

REQUIREMENTS:
- Use simple, everyday language (8th-grade reading level)
- Avoid medical jargon completely
- Be warm and reassuring
- Keep it 80-120 words
- Use "you" and "your" to make it personal
- If risky, explain the doctor has weighed benefits vs risks

PATIENT-FRIENDLY EXPLANATION:"""

    try:
        response = model.generate_content(prompt)
        explanation = response.text.strip()
        return explanation
    except Exception as e:
        print(f"⚠️  LLM error (prescription explanation): {e}")
        # Fallback
        safety_note = ""
        if validation_result.get('status') == 'Risky':
            safety_note = " Your doctor has carefully reviewed potential interactions and determined this is the best treatment for you."
        return f"Your doctor has prescribed {medicine} ({dosage}) to be taken {frequency} for {duration}.{safety_note} Please follow your doctor's instructions carefully and contact them if you have any concerns."


def clear_cache():
    """Clear the explanation cache"""
    global _explanation_cache
    _explanation_cache = {}
    print("✅ LLM cache cleared")


# Test function
if __name__ == '__main__':
    print("=" * 60)
    print("🧠 LLM Service Test")
    print("=" * 60)
    
    # Check availability
    print(f"\n📊 Status:")
    print(f"   Gemini Available: {GEMINI_AVAILABLE}")
    print(f"   API Key Set: {'Yes' if GEMINI_API_KEY else 'No'}")
    print(f"   LLM Enabled: {USE_LLM}")
    print(f"   Model: {LLM_MODEL}")
    print(f"   Service Ready: {is_llm_available()}")
    
    if not is_llm_available():
        print("\n⚠️  LLM service not available. Please:")
        print("   1. Install: pip install google-generativeai python-dotenv")
        print("   2. Get API key from: https://aistudio.google.com/app/apikey")
        print("   3. Create .env file with: GEMINI_API_KEY=your_key_here")
        exit(1)
    
    # Test 1: Patient explanation
    print("\n" + "=" * 60)
    print("📋 Test 1: Patient Explanation Enhancement")
    print("=" * 60)
    
    technical = "Concurrent use of aspirin and warfarin significantly increases bleeding risk due to additive antiplatelet and anticoagulant effects."
    
    patient_exp = enhance_patient_explanation(
        "Aspirin",
        "Warfarin",
        technical,
        "High"
    )
    
    print(f"\nOriginal (Technical):\n{technical}")
    print(f"\nEnhanced (Patient-Friendly):\n{patient_exp}")
    
    # Test 2: Doctor explanation
    print("\n" + "=" * 60)
    print("📋 Test 2: Doctor Explanation Enhancement")
    print("=" * 60)
    
    doctor_exp = enhance_doctor_explanation(
        "Aspirin",
        "Warfarin",
        technical,
        "High",
        patient_age=65
    )
    
    print(f"\nEnhanced (Clinical):\n{doctor_exp}")
    
    # Test 3: Unknown interaction detection
    print("\n" + "=" * 60)
    print("📋 Test 3: Unknown Interaction Detection")
    print("=" * 60)
    
    unknown_result = detect_unknown_interaction(
        "Paracetamol",
        "Ibuprofen"
    )
    
    print(f"\nStatus: {unknown_result['status']}")
    print(f"Confidence: {unknown_result['confidence']}")
    print(f"\nPatient Explanation:\n{unknown_result.get('patient_explanation', 'N/A')}")
    print(f"\nDoctor Explanation:\n{unknown_result.get('doctor_explanation', 'N/A')}")
    
    # Test 4: Recommendations
    print("\n" + "=" * 60)
    print("📋 Test 4: Personalized Recommendations")
    print("=" * 60)
    
    recommendations = generate_recommendations(
        unknown_result,
        patient_age=45,
        patient_gender="Female"
    )
    
    print("\nRecommendations:")
    for i, rec in enumerate(recommendations, 1):
        print(f"   {i}. {rec}")
    
    print("\n" + "=" * 60)
    print("✅ LLM Service Test Complete!")
    print("=" * 60)
