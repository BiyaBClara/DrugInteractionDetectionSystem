from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class Drug(BaseModel):
    id: str
    name: str
    generic_name: str
    category: str
    description: str
    side_effects: List[str]
    contraindications: List[str]
    age_restrictions: Dict[str, Any]  # {"min_age": 18, "max_age": 65, "pediatric_dose": {...}}
    dosage_forms: List[str]  # ["tablet", "liquid", "injection"]

class DosageInfo(BaseModel):
    age_group: str  # "pediatric", "adult", "geriatric"
    min_age: int
    max_age: int
    standard_dose: str
    max_daily_dose: str
    frequency: str

class Interaction(BaseModel):
    drug1_id: str
    drug2_id: str
    severity: str  # "minor", "moderate", "major", "contraindicated"
    description: str
    mechanism: str
    clinical_effect: str
    recommendation: str

class PatientProfile(BaseModel):
    age: int
    weight: Optional[float] = None
    height: Optional[float] = None
    gender: Optional[str] = None
    medical_conditions: List[str] = []
    allergies: List[str] = []
    current_medications: List[str] = []

class PrescriptionInput(BaseModel):
    patient: PatientProfile
    medications: List[str]  # List of drug names or unstructured text
    raw_prescription_text: Optional[str] = None

class DrugInteractionResult(BaseModel):
    drug1: str
    drug2: str
    severity: str
    description: str
    recommendation: str
    clinical_significance: str

class DosageRecommendation(BaseModel):
    drug_name: str
    recommended_dose: str
    frequency: str
    duration: Optional[str] = None
    special_instructions: List[str] = []
    warnings: List[str] = []

class AlternativeDrug(BaseModel):
    name: str
    generic_name: str
    reason: str
    safety_profile: str
    dosage_info: str

class VerificationResult(BaseModel):
    patient_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    interactions: List[DrugInteractionResult]
    dosage_recommendations: List[DosageRecommendation]
    alternative_suggestions: List[AlternativeDrug]
    extracted_drugs: List[Dict[str, Any]]
    safety_alerts: List[str]
    overall_risk_level: str  # "low", "moderate", "high", "critical"
