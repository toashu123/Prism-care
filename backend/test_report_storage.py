"""
Test script for medical report storage system
"""
import os
from database import get_db_stats, ReportModel

print("=" * 60)
print("🧪 Testing Medical Report Storage System")
print("=" * 60)

# Test 1: Database connection
print("\n📊 Test 1: Database Connection")
stats = get_db_stats()
print(f"Status: {stats}")

if stats.get('status') == 'connected':
    print("✅ MongoDB connected successfully")
else:
    print("❌ MongoDB connection failed")
    print("   Make sure MongoDB is running: mongod")
    exit(1)

# Test 2: Create a test report
print("\n📝 Test 2: Creating Test Report")
test_data = {
    "patient_name": "Test Patient",
    "medications": [
        {"medicine": "Aspirin", "dosage": "100mg", "frequency": "Once daily"}
    ],
    "diagnosis": "Test diagnosis"
}

report_id = ReportModel.create_report(
    abha_id="TEST001",
    image_path="/uploads/test.jpg",
    extracted_data=test_data,
    patient_explanation="This is a test explanation for patients in simple terms.",
    doctor_explanation="Clinical summary: Test prescription with standard dosing protocol."
)

if report_id:
    print(f"✅ Report created with ID: {report_id}")
else:
    print("❌ Failed to create report")

# Test 3: Retrieve reports
print("\n📋 Test 3: Retrieving Reports")
patient_reports = ReportModel.get_patient_reports("TEST001")
doctor_reports = ReportModel.get_doctor_reports("TEST001")

print(f"Patient view reports: {len(patient_reports)}")
print(f"Doctor view reports: {len(doctor_reports)}")

if len(patient_reports) > 0:
    print("\n👤 Patient Explanation:")
    print(f"   {patient_reports[0]['explanation']}")
    
if len(doctor_reports) > 0:
    print("\n👨‍⚕️ Doctor Explanation:")
    print(f"   {doctor_reports[0]['explanation']}")

print("\n" + "=" * 60)
print("✅ All tests completed!")
print("=" * 60)
