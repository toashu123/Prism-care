"""
Database Module - MongoDB Connection and Models
Handles medical reports storage with dual explanations
"""
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from pymongo import MongoClient
from bson import ObjectId
from dotenv import load_dotenv

load_dotenv()

# MongoDB Configuration
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'prismcare')

# Initialize MongoDB client
try:
    client = MongoClient(MONGO_URI)
    db = client[MONGO_DB_NAME]
    
    # Collections
    reports_collection = db['medical_reports']
    patients_collection = db['patients']
    prescriptions_collection = db['prescriptions']
    
    # Create indexes for faster queries
    reports_collection.create_index([("abha_id", 1), ("upload_date", -1)])
    patients_collection.create_index("abha_id", unique=True)
    prescriptions_collection.create_index([("abha_id", 1), ("prescribed_date", -1)])
    
    print(f"✅ MongoDB connected: {MONGO_DB_NAME}")
    
except Exception as e:
    print(f"⚠️  MongoDB connection failed: {e}")
    print("   Reports will not be persisted")
    client = None
    db = None
    reports_collection = None
    patients_collection = None
    prescriptions_collection = None


class ReportModel:
    """Medical Report Model"""
    
    @staticmethod
    def create_report(
        abha_id: str,
        image_path: str,
        extracted_data: Dict,
        patient_explanation: str,
        doctor_explanation: str
    ) -> Optional[str]:
        """
        Save a new medical report to database
        
        Returns:
            Report ID if successful, None otherwise
        """
        if reports_collection is None:
            return None
            
        report = {
            "abha_id": abha_id,
            "upload_date": datetime.now(),
            "image_path": image_path,
            "extracted_data": extracted_data,
            "patient_explanation": patient_explanation,
            "doctor_explanation": doctor_explanation,
            "status": "active"
        }
        
        try:
            result = reports_collection.insert_one(report)
            return str(result.inserted_id)
        except Exception as e:
            print(f"Error saving report: {e}")
            return None
    
    @staticmethod
    def get_patient_reports(abha_id: str, limit: int = 10) -> List[Dict]:
        """
        Get all reports for a patient (with patient explanations)
        
        Returns:
            List of reports with patient-friendly explanations
        """
        if reports_collection is None:
            return []
            
        try:
            reports = reports_collection.find(
                {"abha_id": abha_id, "status": "active"}
            ).sort("upload_date", -1).limit(limit)
            
            result = []
            for report in reports:
                result.append({
                    "report_id": str(report["_id"]),
                    "upload_date": report["upload_date"].isoformat(),
                    "medications": report["extracted_data"].get("medications", []),
                    "diagnosis": report["extracted_data"].get("diagnosis", ""),
                    "explanation": report["patient_explanation"],  # Layman's terms
                    "image_path": report["image_path"]
                })
            
            return result
        except Exception as e:
            print(f"Error fetching patient reports: {e}")
            return []
    
    @staticmethod
    def get_doctor_reports(abha_id: str, limit: int = 10) -> List[Dict]:
        """
        Get all reports for a patient (with medical terminology for doctors)
        
        Returns:
            List of reports with medical explanations
        """
        if reports_collection is None:
            return []
            
        try:
            reports = reports_collection.find(
                {"abha_id": abha_id, "status": "active"}
            ).sort("upload_date", -1).limit(limit)
            
            result = []
            for report in reports:
                result.append({
                    "report_id": str(report["_id"]),
                    "upload_date": report["upload_date"].isoformat(),
                    "extracted_data": report["extracted_data"],
                    "explanation": report["doctor_explanation"],  # Medical terms
                    "image_path": report["image_path"]
                })
            
            return result
        except Exception as e:
            print(f"Error fetching doctor reports: {e}")
            return []
    
    @staticmethod
    def get_report_by_id(report_id: str) -> Optional[Dict]:
        """Get a specific report by ID"""
        if reports_collection is None:
            return None
            
        try:
            report = reports_collection.find_one({"_id": ObjectId(report_id)})
            if report:
                report["_id"] = str(report["_id"])
                report["upload_date"] = report["upload_date"].isoformat()
            return report
        except Exception as e:
            print(f"Error fetching report: {e}")
            return None


class PrescriptionModel:
    """Doctor Prescription Advice Model"""
    
    @staticmethod
    def create_prescription(
        abha_id: str,
        doctor_id: str,
        doctor_name: str,
        medicine: str,
        dosage: str,
        frequency: str,
        duration: str,
        doctor_reasoning: str,
        patient_explanation: str,
        validation_result: Dict,
        status: str = "pending"
    ) -> Optional[str]:
        """
        Save a new prescription from doctor to database
        
        Returns:
            Prescription ID if successful, None otherwise
        """
        if prescriptions_collection is None:
            return None
            
        prescription = {
            "abha_id": abha_id,
            "doctor_id": doctor_id,
            "doctor_name": doctor_name,
            "medicine": medicine,
            "dosage": dosage,
            "frequency": frequency,
            "duration": duration,
            "doctor_reasoning": doctor_reasoning,
            "patient_explanation": patient_explanation,
            "validation_result": validation_result,
            "prescribed_date": datetime.now(),
            "status": status,
            "created_at": datetime.now()
        }
        
        try:
            result = prescriptions_collection.insert_one(prescription)
            return str(result.inserted_id)
        except Exception as e:
            print(f"Error saving prescription: {e}")
            return None
    
    @staticmethod
    def get_patient_prescriptions(abha_id: str, limit: int = 20) -> List[Dict]:
        """
        Get all prescriptions for a patient
        
        Returns:
            List of prescriptions with patient-friendly explanations
        """
        if prescriptions_collection is None:
            return []
            
        try:
            prescriptions = prescriptions_collection.find(
                {"abha_id": abha_id}
            ).sort("prescribed_date", -1).limit(limit)
            
            result = []
            for prescription in prescriptions:
                result.append({
                    "prescription_id": str(prescription["_id"]),
                    "doctor_name": prescription["doctor_name"],
                    "medicine": prescription["medicine"],
                    "dosage": prescription["dosage"],
                    "frequency": prescription["frequency"],
                    "duration": prescription["duration"],
                    "patient_explanation": prescription["patient_explanation"],
                    "validation_status": prescription["validation_result"].get("status", "Unknown"),
                    "risk_level": prescription["validation_result"].get("risk_level", "N/A"),
                    "prescribed_date": prescription["prescribed_date"].isoformat(),
                    "status": prescription["status"]
                })
            
            return result
        except Exception as e:
            print(f"Error fetching prescriptions: {e}")
            return []
    
    @staticmethod
    def update_prescription_status(prescription_id: str, status: str) -> bool:
        """Update prescription status (pending -> acknowledged -> started)"""
        if prescriptions_collection is None:
            return False
            
        try:
            result = prescriptions_collection.update_one(
                {"_id": ObjectId(prescription_id)},
                {"$set": {"status": status}}
            )
            return result.modified_count > 0
        except Exception as e:
            print(f"Error updating prescription status: {e}")
            return False
    
    @staticmethod
    def get_prescription_by_id(prescription_id: str) -> Optional[Dict]:
        """Get a specific prescription by ID"""
        if prescriptions_collection is None:
            return None
            
        try:
            prescription = prescriptions_collection.find_one({"_id": ObjectId(prescription_id)})
            if prescription:
                prescription["_id"] = str(prescription["_id"])
                prescription["prescribed_date"] = prescription["prescribed_date"].isoformat()
                prescription["created_at"] = prescription["created_at"].isoformat()
            return prescription
        except Exception as e:
            print(f"Error fetching prescription: {e}")
            return None


def get_db_stats() -> Dict[str, Any]:
    """Get database statistics"""
    if db is None:
        return {"status": "disconnected"}
    
    try:
        return {
            "status": "connected",
            "database": MONGO_DB_NAME,
            "total_reports": reports_collection.count_documents({}),
            "total_patients": patients_collection.count_documents({}),
            "total_prescriptions": prescriptions_collection.count_documents({})
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


if __name__ == "__main__":
    print("=" * 60)
    print("🗄️  Database Module Test")
    print("=" * 60)
    stats = get_db_stats()
    print(f"Status: {stats}")
