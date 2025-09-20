import unittest
import sys
import os

# Add backend directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from nlp_extractor import MedicalNLPExtractor, AdvancedTextProcessor

class TestMedicalNLPExtractor(unittest.TestCase):
    def setUp(self):
        self.extractor = MedicalNLPExtractor()
    
    def test_extract_simple_drug(self):
        """Test extraction of simple drug information"""
        text = "Take aspirin 325mg twice daily"
        result = self.extractor.extract_drug_information(text)
        
        self.assertGreater(len(result), 0)
        self.assertEqual(result[0].name.lower(), "aspirin")
        self.assertIsNotNone(result[0].dosage)
        self.assertIsNotNone(result[0].frequency)
    
    def test_extract_multiple_drugs(self):
        """Test extraction of multiple drugs"""
        text = """
        1. Aspirin 81mg daily for cardiovascular protection
        2. Metformin 500mg twice daily with meals
        3. Lisinopril 10mg once daily for blood pressure
        """
        result = self.extractor.extract_drug_information(text)
        
        self.assertGreaterEqual(len(result), 3)
        drug_names = [drug.name.lower() for drug in result]
        self.assertIn("aspirin", drug_names)
        self.assertIn("metformin", drug_names)
        self.assertIn("lisinopril", drug_names)
    
    def test_parse_prescription_text(self):
        """Test full prescription text parsing"""
        prescription = """
        Patient: John Doe, Age 55
        Rx:
        1. Aspirin 325mg daily
        2. Warfarin 5mg daily, monitor INR
        3. Metformin 1000mg twice daily
        
        Take as directed by physician
        """
        result = self.extractor.parse_prescription_text(prescription)
        
        self.assertIn('extracted_drugs', result)
        self.assertIn('drug_names', result)
        self.assertGreater(len(result['drug_names']), 0)

class TestAdvancedTextProcessor(unittest.TestCase):
    def setUp(self):
        self.processor = AdvancedTextProcessor()
    
    def test_preprocess_text(self):
        """Test text preprocessing"""
        raw_text = "take   aspirin325mg  bid   po"
        processed = self.processor.preprocess_prescription_text(raw_text)
        
        # Should have proper spacing
        self.assertIn("aspirin 325 mg", processed)
        self.assertIn("twice daily", processed)  # bid should be expanded
        self.assertIn("by mouth", processed)    # po should be expanded
    
    def test_extract_patient_age(self):
        """Test patient age extraction"""
        text = "Patient is 45 years old with hypertension"
        patient_info = self.processor.extract_patient_info(text)
        
        self.assertEqual(patient_info.get('age'), 45)
    
    def test_extract_patient_gender(self):
        """Test patient gender extraction"""
        text = "45-year-old male with diabetes"
        patient_info = self.processor.extract_patient_info(text)
        
        self.assertEqual(patient_info.get('gender'), 'male')

if __name__ == "__main__":
    unittest.main()