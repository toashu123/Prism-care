
from mock_abdm_server import save_patients, load_patients, DATA_FILE, DEFAULT_PATIENTS
import os

print("Running immediate file persistence check...")

# Test 1: Check default creation
if not os.path.exists(DATA_FILE):
    print(f"Creating default {DATA_FILE}...")
    load_patients()

if os.path.exists(DATA_FILE):
    print("✅ patients.json exists")
else:
    print("❌ patients.json failed to create")
    exit(1)

# Test 2: Modify and Save
print("Testing save...")
data = load_patients()
test_id = "TEST_PATIENT_999"
data[test_id] = {"name": "Test Persistence"}
save_patients(data)

# Test 3: Reload and Verify
print("Testing reload...")
data_reloaded = load_patients()
if test_id in data_reloaded:
    print("✅ Persistence verified: Test patient saved and loaded.")
else:
    print("❌ Persistence failed: Test patient not found.")

# Cleanup
if test_id in data:
    del data[test_id]
    save_patients(data)
    print("✅ Cleanup complete.")
