"""
Consent Management Model for PrismCare
Handles patient consent for doctors to access full medical history
"""
from datetime import datetime
from typing import Optional, List, Dict
from pymongo import MongoClient
from bson import ObjectId
import os
from dotenv import load_dotenv

load_dotenv()

# MongoDB Configuration
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'prismcare')

# Initialize MongoDB client
try:
    client = MongoClient(MONGO_URI)
    db = client[MONGO_DB_NAME]
    consents_collection = db['patient_consents']
    
    # Create indexes for faster queries
    consents_collection.create_index([("patient_id", 1), ("doctor_id", 1)], unique=True)
    consents_collection.create_index("patient_id")
    consents_collection.create_index("doctor_id")
    
    print(f"✅ Consent system initialized")
    
except Exception as e:
    print(f"⚠️  MongoDB connection failed for consent system: {e}")
    client = None
    db = None
    consents_collection = None


class ConsentModel:
    """Patient Consent Management Model"""
    
    @staticmethod
    def grant_consent(patient_id: str, doctor_id: str, doctor_name: str) -> bool:
        """
        Grant consent for a doctor to access patient's full medical history
        
        Returns:
            True if successful, False otherwise
        """
        if consents_collection is None:
            return False
            
        try:
            consent = {
                "patient_id": patient_id,
                "doctor_id": doctor_id,
                "doctor_name": doctor_name,
                "status": "granted",
                "granted_date": datetime.now(),
                "revoked_date": None,
                "created_at": datetime.now(),
                "updated_at": datetime.now()
            }
            
            # Upsert: update if exists, insert if not
            consents_collection.update_one(
                {"patient_id": patient_id, "doctor_id": doctor_id},
                {"$set": consent},
                upsert=True
            )
            return True
            
        except Exception as e:
            print(f"Error granting consent: {e}")
            return False
    
    @staticmethod
    def revoke_consent(patient_id: str, doctor_id: str) -> bool:
        """
        Revoke consent for a doctor to access patient's full medical history
        
        Returns:
            True if successful, False otherwise
        """
        if consents_collection is None:
            return False
            
        try:
            result = consents_collection.update_one(
                {"patient_id": patient_id, "doctor_id": doctor_id},
                {
                    "$set": {
                        "status": "revoked",
                        "revoked_date": datetime.now(),
                        "updated_at": datetime.now()
                    }
                }
            )
            return result.modified_count > 0
            
        except Exception as e:
            print(f"Error revoking consent: {e}")
            return False
    
    @staticmethod
    def check_consent(patient_id: str, doctor_id: str) -> bool:
        """
        Check if a doctor has active consent to access patient's full medical history
        
        Returns:
            True if consent is granted, False otherwise
        """
        if consents_collection is None:
            return False
            
        try:
            consent = consents_collection.find_one({
                "patient_id": patient_id,
                "doctor_id": doctor_id,
                "status": "granted"
            })
            return consent is not None
            
        except Exception as e:
            print(f"Error checking consent: {e}")
            return False
    
    @staticmethod
    def get_patient_consents(patient_id: str) -> List[Dict]:
        """
        Get all consents for a patient (granted and revoked)
        
        Returns:
            List of consent records
        """
        if consents_collection is None:
            return []
            
        try:
            consents = consents_collection.find({"patient_id": patient_id})
            
            result = []
            for consent in consents:
                result.append({
                    "consent_id": str(consent["_id"]),
                    "doctor_id": consent["doctor_id"],
                    "doctor_name": consent["doctor_name"],
                    "status": consent["status"],
                    "granted_date": consent["granted_date"].isoformat() if consent.get("granted_date") else None,
                    "revoked_date": consent["revoked_date"].isoformat() if consent.get("revoked_date") else None
                })
            
            return result
            
        except Exception as e:
            print(f"Error fetching patient consents: {e}")
            return []
    
    @staticmethod
    def get_doctor_consents(doctor_id: str) -> List[Dict]:
        """
        Get all patients who have granted consent to a doctor
        
        Returns:
            List of patient IDs with active consent
        """
        if consents_collection is None:
            return []
            
        try:
            consents = consents_collection.find({
                "doctor_id": doctor_id,
                "status": "granted"
            })
            
            result = []
            for consent in consents:
                result.append({
                    "consent_id": str(consent["_id"]),
                    "patient_id": consent["patient_id"],
                    "granted_date": consent["granted_date"].isoformat()
                })
            
            return result
            
        except Exception as e:
            print(f"Error fetching doctor consents: {e}")
            return []


if __name__ == "__main__":
    print("=" * 60)
    print("🔒 Consent Management System Test")
    print("=" * 60)
    
    # Test consent operations
    print("\n1. Granting consent...")
    success = ConsentModel.grant_consent("ABHA001", "DR001", "Dr. Smith")
    print(f"   Result: {'✅ Success' if success else '❌ Failed'}")
    
    print("\n2. Checking consent...")
    has_consent = ConsentModel.check_consent("ABHA001", "DR001")
    print(f"   Result: {'✅ Consent granted' if has_consent else '❌ No consent'}")
    
    print("\n3. Getting patient consents...")
    consents = ConsentModel.get_patient_consents("ABHA001")
    print(f"   Found {len(consents)} consent(s)")
    
    print("\n4. Revoking consent...")
    success = ConsentModel.revoke_consent("ABHA001", "DR001")
    print(f"   Result: {'✅ Success' if success else '❌ Failed'}")
    
    print("\n5. Checking consent after revocation...")
    has_consent = ConsentModel.check_consent("ABHA001", "DR001")
    print(f"   Result: {'✅ Consent granted' if has_consent else '❌ No consent'}")
