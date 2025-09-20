from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Dict, Any
import uvicorn
from datetime import datetime
import logging

from models import (
    PrescriptionInput, VerificationResult, PatientProfile, 
    DrugInteractionResult, DosageRecommendation, AlternativeDrug
)
from drug_utils import PrescriptionVerifier
from nlp_extractor import MedicalNLPExtractor, AdvancedTextProcessor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Prescription Verification System",
    description="AI-powered prescription verification with drug interaction detection, age-specific dosage recommendations, and alternative medication suggestions",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize core components
prescription_verifier = PrescriptionVerifier()
nlp_extractor = MedicalNLPExtractor()
text_processor = AdvancedTextProcessor()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Prescription Verification System API",
        "version": "1.0.0",
        "status": "active",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    try:
        # Test database connectivity
        drug_count = len(prescription_verifier.drug_db.drugs)
        interaction_count = len(prescription_verifier.drug_db.interactions)
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "database": {
                "drugs_loaded": drug_count,
                "interactions_loaded": interaction_count,
                "status": "connected"
            },
            "services": {
                "nlp_extractor": "active",
                "prescription_verifier": "active",
                "drug_database": "active"
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "error": str(e)}
        )

@app.post("/verify-prescription", response_model=VerificationResult)
async def verify_prescription(prescription: PrescriptionInput):
    """
    Main endpoint to verify a prescription
    
    This endpoint performs:
    1. NLP extraction of drug information from unstructured text
    2. Drug interaction detection
    3. Age-appropriate dosage recommendations
    4. Alternative medication suggestions
    5. Safety alert generation
    """
    try:
        logger.info(f"Processing prescription for patient age {prescription.patient.age}")
        
        # Extract drugs from raw prescription text if provided
        extracted_drugs_data = []
        medications = prescription.medications.copy()
        
        if prescription.raw_prescription_text:
            # Preprocess the text
            cleaned_text = text_processor.preprocess_prescription_text(
                prescription.raw_prescription_text
            )
            
            # Extract drug information
            extraction_result = nlp_extractor.parse_prescription_text(cleaned_text)
            extracted_drugs_data = extraction_result["extracted_drugs"]
            
            # Add extracted drug names to medications list
            for drug_name in extraction_result["drug_names"]:
                if drug_name not in medications:
                    medications.append(drug_name)
            
            logger.info(f"Extracted {len(extracted_drugs_data)} drugs from text")
        
        # Verify the prescription
        verification_result = prescription_verifier.verify_prescription(
            patient=prescription.patient,
            medications=medications,
            extracted_drugs=extracted_drugs_data
        )
        
        logger.info(f"Verification completed with risk level: {verification_result.overall_risk_level}")
        
        return verification_result
        
    except Exception as e:
        logger.error(f"Error verifying prescription: {e}")
        raise HTTPException(status_code=500, detail=f"Verification failed: {str(e)}")

@app.post("/extract-drugs")
async def extract_drugs_from_text(data: Dict[str, str]):
    """
    Extract structured drug information from unstructured medical text
    """
    try:
        raw_text = data.get("text", "")
        if not raw_text.strip():
            raise HTTPException(status_code=400, detail="No text provided")
        
        # Preprocess text
        cleaned_text = text_processor.preprocess_prescription_text(raw_text)
        
        # Extract drug information
        result = nlp_extractor.parse_prescription_text(cleaned_text)
        
        # Also try to extract patient information
        patient_info = text_processor.extract_patient_info(cleaned_text)
        result["patient_info"] = patient_info
        
        logger.info(f"Extracted {len(result['drug_names'])} drugs from text")
        
        return result
        
    except Exception as e:
        logger.error(f"Error extracting drugs: {e}")
        raise HTTPException(status_code=500, detail=f"Drug extraction failed: {str(e)}")

@app.get("/check-interactions")
async def check_drug_interactions(drug_names: str):
    """
    Check for interactions between specified drugs
    
    Args:
        drug_names: Comma-separated list of drug names
    """
    try:
        if not drug_names.strip():
            raise HTTPException(status_code=400, detail="No drug names provided")
        
        drugs = [name.strip() for name in drug_names.split(",") if name.strip()]
        
        if len(drugs) < 2:
            return {"interactions": [], "message": "At least 2 drugs required for interaction checking"}
        
        interactions = prescription_verifier.drug_db.find_drug_interactions(drugs)
        
        return {
            "drug_names": drugs,
            "interactions": [interaction.dict() for interaction in interactions],
            "interaction_count": len(interactions),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error checking interactions: {e}")
        raise HTTPException(status_code=500, detail=f"Interaction check failed: {str(e)}")

@app.get("/get-drug-info/{drug_name}")
async def get_drug_information(drug_name: str):
    """
    Get detailed information about a specific drug
    """
    try:
        drug = prescription_verifier.drug_db.get_drug_by_name(drug_name)
        
        if not drug:
            raise HTTPException(status_code=404, detail=f"Drug '{drug_name}' not found in database")
        
        return {
            "drug_info": drug.dict() if hasattr(drug, 'dict') else {
                "name": drug.name,
                "generic_name": drug.generic_name,
                "category": drug.category,
                "description": drug.description,
                "side_effects": drug.side_effects,
                "contraindications": drug.contraindications,
                "age_restrictions": drug.age_restrictions
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting drug info: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve drug information: {str(e)}")

@app.post("/calculate-dosage")
async def calculate_age_appropriate_dosage(data: Dict[str, Any]):
    """
    Calculate age-appropriate dosage for a specific drug and patient
    """
    try:
        drug_name = data.get("drug_name")
        patient_age = data.get("patient_age")
        
        if not drug_name or patient_age is None:
            raise HTTPException(
                status_code=400, 
                detail="Both drug_name and patient_age are required"
            )
        
        drug = prescription_verifier.drug_db.get_drug_by_name(drug_name)
        if not drug:
            raise HTTPException(status_code=404, detail=f"Drug '{drug_name}' not found")
        
        dosage_rec = prescription_verifier.dosage_calc.calculate_age_appropriate_dosage(
            drug, patient_age
        )
        
        return {
            "dosage_recommendation": dosage_rec.dict(),
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error calculating dosage: {e}")
        raise HTTPException(status_code=500, detail=f"Dosage calculation failed: {str(e)}")

@app.get("/get-alternatives/{drug_name}")
async def get_drug_alternatives(drug_name: str, patient_age: int = 30):
    """
    Get alternative medications for a given drug
    """
    try:
        # Create a basic patient profile
        patient = PatientProfile(age=patient_age)
        
        alternatives = prescription_verifier.alt_finder.find_alternatives(
            drug_name, patient, "safety"
        )
        
        return {
            "original_drug": drug_name,
            "alternatives": [alt.dict() for alt in alternatives],
            "count": len(alternatives),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error finding alternatives: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to find alternatives: {str(e)}")

@app.get("/database-stats")
async def get_database_statistics():
    """
    Get statistics about the drug database
    """
    try:
        drug_count = len([d for d in prescription_verifier.drug_db.drugs.values() if hasattr(d, 'id')])
        interaction_count = len(prescription_verifier.drug_db.interactions)
        
        # Count drugs by category
        categories = {}
        for drug in prescription_verifier.drug_db.drugs.values():
            if hasattr(drug, 'category'):
                categories[drug.category] = categories.get(drug.category, 0) + 1
        
        return {
            "database_statistics": {
                "total_drugs": drug_count,
                "total_interactions": interaction_count,
                "drug_categories": categories,
                "last_updated": datetime.now().isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting database stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get database statistics: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "app_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
