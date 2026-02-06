
import sys
import llm_service
import io

# Force UTF-8 for stdout
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Open file for logging
log_file = open("full_test_results.txt", "w", encoding="utf-8")

def log(msg):
    print(msg)
    log_file.write(msg + "\n")

log("=" * 60)
log("🧠 LLM Service Comprehensive Test")
log("=" * 60)

if not llm_service.is_llm_available():
    log("❌ LLM Service not available")
    sys.exit(1)

log("✅ Service Available")

try:
    # Test 1
    log("\n📋 Test 1: Patient Explanation")
    tech = "Concurrent use of aspirin and warfarin significantly increases bleeding risk due to additive antiplatelet and anticoagulant effects."
    res = llm_service.enhance_patient_explanation("Aspirin", "Warfarin", tech, "High")
    log(f"Result: {res}")

    # Test 3 (Unknown)
    log("\n📋 Test 3: Unknown Interaction")
    unknown = llm_service.detect_unknown_interaction("Paracetamol", "Ibuprofen")
    log(f"Status: {unknown['status']}")
    log(f"Explanation: {unknown.get('patient_explanation')}")

except Exception as e:
    log(f"❌ Error: {e}")

log_file.close()
