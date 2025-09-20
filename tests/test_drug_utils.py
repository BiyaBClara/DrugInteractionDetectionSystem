import unittest
import sys
import os

# Add backend directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from drug_utils import DrugDatabase, DosageCalculator, AlternativeFinder, PrescriptionVerifier
from models import PatientProfile, Drug

class TestDrugDatabase(unittest.TestCase):
    def setUp(self):
        self.db = DrugDatabase()
    
    def test_drug_loading(self):
        """Test that drugs are loaded correctly"""
        self.assertGreater(len(self.db.drugs), 0, "Should load drugs from database")
    
    def test_get_drug_by_name(self):
        """Test drug lookup by name"""
        aspirin = self.db.get_drug_by_name("aspirin")
        self.assertIsNotNone(aspirin, "Should find Aspirin in database")
        self.assertEqual(aspirin.name.lower(), "aspirin")
    
    def test_find_drug_interactions(self):
        """Test drug interaction detection"""
        interactions = self.db.find_drug_interactions(["aspirin", "warfarin"])
        self.assertGreater(len(interactions), 0, "Should find interactions between Aspirin and Warfarin")

class TestDosageCalculator(unittest.TestCase):
    def setUp(self):
        self.calculator = DosageCalculator()
        self.db = DrugDatabase()
    
    def test_pediatric_dosage(self):
        """Test pediatric dosage calculation"""
        aspirin = self.db.get_drug_by_name("aspirin")
        if aspirin:
            recommendation = self.calculator.calculate_age_appropriate_dosage(aspirin, 12)
            self.assertIsNotNone(recommendation)
            self.assertEqual(recommendation.drug_name, aspirin.name)
    
    def test_geriatric_dosage(self):
        """Test geriatric dosage calculation"""
        aspirin = self.db.get_drug_by_name("aspirin")
        if aspirin:
            recommendation = self.calculator.calculate_age_appropriate_dosage(aspirin, 75)
            self.assertIsNotNone(recommendation)
            # Should have warnings for elderly patients
            self.assertGreater(len(recommendation.warnings + recommendation.special_instructions), 0)

class TestPrescriptionVerifier(unittest.TestCase):
    def setUp(self):
        self.verifier = PrescriptionVerifier()
    
    def test_verify_prescription_basic(self):
        """Test basic prescription verification"""
        patient = PatientProfile(age=45, medical_conditions=["hypertension"])
        medications = ["aspirin", "lisinopril"]
        
        result = self.verifier.verify_prescription(patient, medications)
        
        self.assertIsNotNone(result)
        self.assertIn(result.overall_risk_level, ["low", "moderate", "high", "critical"])
    
    def test_high_risk_combination(self):
        """Test high-risk drug combination"""
        patient = PatientProfile(age=65)
        medications = ["aspirin", "warfarin"]  # Known major interaction
        
        result = self.verifier.verify_prescription(patient, medications)
        
        # Should detect the interaction
        self.assertGreater(len(result.interactions), 0)
        # Should be high risk due to major interaction
        self.assertIn(result.overall_risk_level, ["high", "critical"])

if __name__ == "__main__":
    unittest.main()
