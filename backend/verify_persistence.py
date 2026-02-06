
import os
import json
import unittest
import tempfile
from mock_abdm_server import app, DATA_FILE, save_patients, DEFAULT_PATIENTS

class TestABDMPersistence(unittest.TestCase):
    
    def setUp(self):
        # Use a temporary file for testing
        self.test_db_file = "test_patients.json"
        # Monkey patch the DATA_FILE in the module (if possible) or just rely on the fact 
        # that we are effectively testing the logic. 
        # Since I can't easily change the DATA_FILE constant in the imported module without reloading,
        # I will test the endpoints and check if the real file is created.
        # Alternatively, I can backup the real file.
        
        self.client = app.test_client()
        self.client.testing = True

    def test_1_create_patient(self):
        """Test creating a new patient"""
        print("\nTesting Patient Creation...")
        payload = {
            "name": "Test User",
            "age": 25,
            "gender": "Female"
        }
        response = self.client.post('/fhir/Patient', 
                                  data=json.dumps(payload),
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertIn("identifier", data)
        print(f"✅ Created patient with ID: {data['identifier']}")
        return data['identifier']

    def test_2_add_medication(self):
        """Test adding medication"""
        print("\nTesting Medication Addition...")
        # First create a patient
        pid = self.test_1_create_patient()
        
        payload = {
            "patient": pid,
            "medicine": "Amoxicillin",
            "dosage": "500mg",
            "frequency": "Twice daily"
        }
        response = self.client.post('/fhir/MedicationRequest',
                                  data=json.dumps(payload),
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, 201)
        print("✅ Added medication successfully")
        
        # Verify it persisted to file
        print(f"Checking file {DATA_FILE}...")
        self.assertTrue(os.path.exists(DATA_FILE))
        
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
            self.assertIn(pid, data)
            self.assertEqual(data[pid]['medication_history'][-1]['medicine'], "Amoxicillin")
            print("✅ Data verified in JSON file")

if __name__ == '__main__':
    unittest.main()
