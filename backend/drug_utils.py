import json
import os
from typing import List, Dict, Any, Optional, Tuple
from models import (
    Drug, Interaction, PatientProfile, DrugInteractionResult, 
    DosageRecommendation, AlternativeDrug, VerificationResult
)
from datetime import datetime

class DrugDatabase:
    def __init__(self, drugs_file: str = "database/drugs.json", interactions_file: str = "database/interactions.json"):
        self.drugs_file = drugs_file
        self.interactions_file = interactions_file
        self.drugs = {}
        self.interactions = []
        self.load_data()
    
    def load_data(self):
        """Load drug and interaction data from JSON files"""
        try:
            # Load drugs
            if os.path.exists(self.drugs_file):
                with open(self.drugs_file, 'r') as f:
                    data = json.load(f)
                    for drug_data in data.get("drugs", []):
                        drug = Drug(**drug_data)
                        self.drugs[drug.id] = drug
                        # Also index by name for easy lookup
                        self.drugs[drug.name.lower()] = drug
                        self.drugs[drug.generic_name.lower()] = drug
            
            # Load interactions
            if os.path.exists(self.interactions_file):
                with open(self.interactions_file, 'r') as f:
                    data = json.load(f)
                    for interaction_data in data.get("interactions", []):
                        interaction = Interaction(**interaction_data)
                        self.interactions.append(interaction)
        except Exception as e:
            print(f"Error loading database: {e}")
    
    def get_drug_by_name(self, name: str) -> Optional[Drug]:
        """Get drug by name (case-insensitive)"""
        return self.drugs.get(name.lower())
    
    def find_drug_interactions(self, drug_names: List[str]) -> List[DrugInteractionResult]:
        """Find interactions between provided drugs"""
        interactions = []
        drug_ids = []
        
        # Get drug IDs from names
        for name in drug_names:
            drug = self.get_drug_by_name(name)
            if drug:
                drug_ids.append(drug.id)
        
        # Check for interactions
        for interaction in self.interactions:
            if (interaction.drug1_id in drug_ids or any(self.drugs.get(did, {}).name.lower() == interaction.drug1_id.split('_')[0] for did in drug_ids)) and \
               (interaction.drug2_id in drug_ids or any(self.drugs.get(did, {}).name.lower() == interaction.drug2_id.split('_')[0] for did in drug_ids)):
                
                drug1_name = self._get_drug_name_by_id(interaction.drug1_id)
                drug2_name = self._get_drug_name_by_id(interaction.drug2_id)
                
                interactions.append(DrugInteractionResult(
                    drug1=drug1_name,
                    drug2=drug2_name,
                    severity=interaction.severity,
                    description=interaction.description,
                    recommendation=interaction.recommendation,
                    clinical_significance=interaction.clinical_effect
                ))
        
        return interactions
    
    def _get_drug_name_by_id(self, drug_id: str) -> str:
        """Helper to get drug name by ID"""
        for drug in self.drugs.values():
            if hasattr(drug, 'id') and drug.id == drug_id:
                return drug.name
        return drug_id.split('_')[0].title()

class DosageCalculator:
    @staticmethod
    def calculate_age_appropriate_dosage(drug: Drug, patient_age: int, indication: str = "standard") -> DosageRecommendation:
        """Calculate age-appropriate dosage for a drug"""
        warnings = []
        special_instructions = []
        
        # Determine age group
        if patient_age < 18:
            age_group = "pediatric"
        elif patient_age >= 65:
            age_group = "geriatric"
        else:
            age_group = "adult"
        
        # Check age restrictions
        min_age = drug.age_restrictions.get("min_age", 0)
        if patient_age < min_age:
            warnings.append(f"Patient age ({patient_age}) is below minimum recommended age ({min_age})")
        
        # Get dosage info
        dosage_info = drug.dosage_info.get(age_group, drug.dosage_info.get("adult", {}))
        
        if age_group == "pediatric" and "pediatric_special" in drug.age_restrictions:
            warnings.append(drug.age_restrictions["pediatric_special"])
        
        if age_group == "geriatric" and "geriatric_caution" in drug.age_restrictions:
            special_instructions.append(drug.age_restrictions["geriatric_caution"])
        
        # Determine recommended dose
        if isinstance(dosage_info, dict):
            recommended_dose = dosage_info.get("standard", dosage_info.get("initial", "Consult prescriber"))
            frequency = "As prescribed"
        else:
            recommended_dose = "Consult prescriber for age-appropriate dosing"
            frequency = "As prescribed"
        
        return DosageRecommendation(
            drug_name=drug.name,
            recommended_dose=recommended_dose,
            frequency=frequency,
            special_instructions=special_instructions,
            warnings=warnings
        )

class AlternativeFinder:
    def __init__(self, drug_db: DrugDatabase):
        self.drug_db = drug_db
    
    def find_alternatives(self, drug_name: str, patient: PatientProfile, reason: str = "interaction") -> List[AlternativeDrug]:
        """Find alternative drugs based on category and patient profile"""
        alternatives = []
        original_drug = self.drug_db.get_drug_by_name(drug_name)
        
        if not original_drug:
            return alternatives
        
        # Find drugs in the same category
        for drug in self.drug_db.drugs.values():
            if (hasattr(drug, 'category') and 
                drug.category == original_drug.category and 
                drug.name != original_drug.name and
                hasattr(drug, 'id')):  # Ensure it's a proper drug object, not a duplicate reference
                
                # Check if alternative is suitable for patient age
                min_age = drug.age_restrictions.get("min_age", 0)
                if patient.age >= min_age:
                    alternatives.append(AlternativeDrug(
                        name=drug.name,
                        generic_name=drug.generic_name,
                        reason=f"Safer alternative to avoid {reason}",
                        safety_profile="Generally well tolerated",
                        dosage_info="Age-appropriate dosing available"
                    ))
        
        return alternatives[:3]  # Return top 3 alternatives

class PrescriptionVerifier:
    def __init__(self):
        self.drug_db = DrugDatabase()
        self.dosage_calc = DosageCalculator()
        self.alt_finder = AlternativeFinder(self.drug_db)
    
    def verify_prescription(self, patient: PatientProfile, medications: List[str], extracted_drugs: List[Dict] = None) -> VerificationResult:
        """Main verification function"""
        # Find drug interactions
        interactions = self.drug_db.find_drug_interactions(medications)
        
        # Calculate dosage recommendations
        dosage_recommendations = []
        for med_name in medications:
            drug = self.drug_db.get_drug_by_name(med_name)
            if drug:
                dosage_rec = self.dosage_calc.calculate_age_appropriate_dosage(drug, patient.age)
                dosage_recommendations.append(dosage_rec)
        
        # Find alternatives for problematic combinations
        alternatives = []
        for interaction in interactions:
            if interaction.severity in ["major", "contraindicated"]:
                alts = self.alt_finder.find_alternatives(interaction.drug1, patient, "drug interaction")
                alternatives.extend(alts)
        
        # Generate safety alerts
        safety_alerts = self._generate_safety_alerts(patient, medications, interactions)
        
        # Determine overall risk level
        risk_level = self._calculate_risk_level(interactions, safety_alerts)
        
        return VerificationResult(
            interactions=interactions,
            dosage_recommendations=dosage_recommendations,
            alternative_suggestions=alternatives[:5],  # Limit to 5 alternatives
            extracted_drugs=extracted_drugs or [],
            safety_alerts=safety_alerts,
            overall_risk_level=risk_level
        )
    
    def _generate_safety_alerts(self, patient: PatientProfile, medications: List[str], interactions: List[DrugInteractionResult]) -> List[str]:
        """Generate safety alerts based on patient profile and medications"""
        alerts = []
        
        # Age-based alerts
        if patient.age < 18:
            alerts.append("Pediatric patient - verify all dosages are age-appropriate")
        elif patient.age >= 65:
            alerts.append("Geriatric patient - increased risk of adverse effects and drug interactions")
        
        # Interaction-based alerts
        major_interactions = [i for i in interactions if i.severity == "major"]
        if major_interactions:
            alerts.append(f"CRITICAL: {len(major_interactions)} major drug interaction(s) detected")
        
        contraindicated = [i for i in interactions if i.severity == "contraindicated"]
        if contraindicated:
            alerts.append(f"DANGER: {len(contraindicated)} contraindicated drug combination(s) detected")
        
        # Medical condition alerts
        for condition in patient.medical_conditions:
            if "kidney" in condition.lower() or "renal" in condition.lower():
                alerts.append("Patient has kidney conditions - verify all drugs are safe for renal impairment")
            elif "liver" in condition.lower() or "hepatic" in condition.lower():
                alerts.append("Patient has liver conditions - verify all drugs are safe for hepatic impairment")
        
        return alerts
    
    def _calculate_risk_level(self, interactions: List[DrugInteractionResult], safety_alerts: List[str]) -> str:
        """Calculate overall risk level"""
        if any("DANGER" in alert for alert in safety_alerts):
            return "critical"
        elif any("CRITICAL" in alert for alert in safety_alerts) or any(i.severity == "major" for i in interactions):
            return "high"
        elif len(interactions) > 2 or any("risk" in alert.lower() for alert in safety_alerts):
            return "moderate"
        else:
            return "low"