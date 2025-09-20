import re
import json
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

@dataclass
class ExtractedDrug:
    name: str
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    duration: Optional[str] = None
    route: Optional[str] = None
    instructions: Optional[str] = None
    confidence: float = 0.0

class MedicalNLPExtractor:
    def __init__(self):
        # Common drug name patterns
        self.drug_patterns = [
            r'\b(?:aspirin|ibuprofen|acetaminophen|paracetamol|warfarin|metformin|lisinopril|atorvastatin|omeprazole|sertraline)\b',
            r'\b[A-Z][a-z]+(?:in|ol|ide|ate|ine|osin|pril|statin|zole|tine)\b',  # Common drug suffixes
        ]
        
        # Dosage patterns
        self.dosage_patterns = [
            r'\b(\d+(?:\.\d+)?)\s*(?:mg|milligrams?|g|grams?|mcg|micrograms?|units?|iu|mL|ml)\b',
            r'\b(\d+(?:\.\d+)?)\s*(?:mg/kg|mg/m2)\b',
            r'\bone\s+(?:tablet|capsule|pill)\b',
            r'\btwo\s+(?:tablets|capsules|pills)\b',
        ]
        
        # Frequency patterns
        self.frequency_patterns = [
            r'\b(?:once|twice|three times?|four times?)\s+(?:daily|a day|per day)\b',
            r'\b(?:daily|bid|tid|qid|q\d+h|every \d+ hours?)\b',
            r'\b(?:morning|evening|bedtime|before meals?|after meals?)\b',
            r'\b(?:as needed|prn|when necessary)\b',
        ]
        
        # Duration patterns
        self.duration_patterns = [
            r'\bfor \d+ (?:days?|weeks?|months?)\b',
            r'\b\d+ (?:days?|weeks?|months?) course\b',
            r'\bcontinue (?:indefinitely|until|for)\b',
        ]
        
        # Route patterns
        self.route_patterns = [
            r'\b(?:oral|orally|by mouth|po)\b',
            r'\b(?:intravenous|iv|intravenously)\b',
            r'\b(?:intramuscular|im|subcutaneous|sc)\b',
            r'\b(?:topical|applied to)\b',
        ]
        
        # Load common drug names database
        self.known_drugs = self._load_known_drugs()
    
    def _load_known_drugs(self) -> List[str]:
        """Load known drug names from various sources"""
        common_drugs = [
            # Pain/Inflammation
            "aspirin", "ibuprofen", "acetaminophen", "paracetamol", "naproxen", "diclofenac",
            # Cardiovascular
            "warfarin", "lisinopril", "atorvastatin", "metoprolol", "amlodipine", "enalapril",
            # Diabetes
            "metformin", "insulin", "glipizide", "glyburide", "pioglitazone",
            # Antibiotics
            "amoxicillin", "azithromycin", "ciprofloxacin", "doxycycline", "penicillin",
            # Mental Health
            "sertraline", "fluoxetine", "lorazepam", "alprazolam", "clonazepam",
            # Gastrointestinal
            "omeprazole", "ranitidine", "pantoprazole", "simethicone",
            # Respiratory
            "albuterol", "montelukast", "prednisone", "budesonide"
        ]
        return common_drugs
    
    def extract_drug_information(self, text: str) -> List[ExtractedDrug]:
        """
        Extract structured drug information from unstructured medical text
        """
        text = text.lower().strip()
        extracted_drugs = []
        
        # Split text into sentences for better parsing
        sentences = re.split(r'[.;]\s+', text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # Try to extract drug information from this sentence
            drug_info = self._extract_from_sentence(sentence)
            if drug_info:
                extracted_drugs.extend(drug_info)
        
        return extracted_drugs
    
    def _extract_from_sentence(self, sentence: str) -> List[ExtractedDrug]:
        """Extract drug information from a single sentence"""
        drugs = []
        
        # Find potential drug names
        drug_names = self._find_drug_names(sentence)
        
        for drug_name in drug_names:
            # Extract associated information for this drug
            dosage = self._extract_dosage(sentence, drug_name)
            frequency = self._extract_frequency(sentence)
            duration = self._extract_duration(sentence)
            route = self._extract_route(sentence)
            instructions = self._extract_instructions(sentence)
            
            # Calculate confidence score
            confidence = self._calculate_confidence(drug_name, dosage, frequency)
            
            drugs.append(ExtractedDrug(
                name=drug_name,
                dosage=dosage,
                frequency=frequency,
                duration=duration,
                route=route,
                instructions=instructions,
                confidence=confidence
            ))
        
        return drugs
    
    def _find_drug_names(self, sentence: str) -> List[str]:
        """Find potential drug names in the sentence"""
        found_drugs = []
        
        # Check against known drugs list
        for drug in self.known_drugs:
            if re.search(r'\b' + re.escape(drug) + r'\b', sentence, re.IGNORECASE):
                found_drugs.append(drug.title())
        
        # Use pattern matching for drug-like words
        for pattern in self.drug_patterns:
            matches = re.finditer(pattern, sentence, re.IGNORECASE)
            for match in matches:
                drug_name = match.group().title()
                if drug_name.lower() not in [d.lower() for d in found_drugs]:
                    found_drugs.append(drug_name)
        
        return found_drugs
    
    def _extract_dosage(self, sentence: str, drug_name: str) -> Optional[str]:
        """Extract dosage information"""
        # Look for dosage patterns near the drug name
        drug_pos = sentence.lower().find(drug_name.lower())
        if drug_pos == -1:
            return None
        
        # Search in a window around the drug name
        window_start = max(0, drug_pos - 50)
        window_end = min(len(sentence), drug_pos + len(drug_name) + 50)
        window = sentence[window_start:window_end]
        
        for pattern in self.dosage_patterns:
            match = re.search(pattern, window, re.IGNORECASE)
            if match:
                return match.group()
        
        return None
    
    def _extract_frequency(self, sentence: str) -> Optional[str]:
        """Extract frequency information"""
        for pattern in self.frequency_patterns:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                return match.group()
        return None
    
    def _extract_duration(self, sentence: str) -> Optional[str]:
        """Extract duration information"""
        for pattern in self.duration_patterns:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                return match.group()
        return None
    
    def _extract_route(self, sentence: str) -> Optional[str]:
        """Extract route of administration"""
        for pattern in self.route_patterns:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                return match.group()
        return "oral"  # Default assumption
    
    def _extract_instructions(self, sentence: str) -> Optional[str]:
        """Extract special instructions"""
        instruction_patterns = [
            r'(?:take|give|administer) (?:with|without) (?:food|meals?)',
            r'(?:before|after) (?:meals?|eating)',
            r'(?:on an empty stomach|with plenty of water)',
            r'(?:do not (?:crush|chew|break))',
            r'(?:may cause (?:dizziness|drowsiness))',
        ]
        
        for pattern in instruction_patterns:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                return match.group()
        
        return None
    
    def _calculate_confidence(self, drug_name: str, dosage: Optional[str], frequency: Optional[str]) -> float:
        """Calculate confidence score for extraction"""
        confidence = 0.0
        
        # Base confidence for finding a drug name
        if drug_name.lower() in self.known_drugs:
            confidence += 0.4
        else:
            confidence += 0.2
        
        # Additional confidence for finding dosage
        if dosage:
            confidence += 0.3
        
        # Additional confidence for finding frequency
        if frequency:
            confidence += 0.3
        
        return min(confidence, 1.0)
    
    def parse_prescription_text(self, prescription_text: str) -> Dict[str, Any]:
        """
        Main function to parse prescription text and return structured data
        """
        extracted_drugs = self.extract_drug_information(prescription_text)
        
        # Convert to dictionary format
        result = {
            "extracted_drugs": [],
            "drug_names": [],
            "confidence_scores": [],
            "parsing_notes": []
        }
        
        for drug in extracted_drugs:
            result["extracted_drugs"].append({
                "name": drug.name,
                "dosage": drug.dosage,
                "frequency": drug.frequency,
                "duration": drug.duration,
                "route": drug.route,
                "instructions": drug.instructions,
                "confidence": drug.confidence
            })
            result["drug_names"].append(drug.name)
            result["confidence_scores"].append(drug.confidence)
        
        # Add parsing quality assessment
        avg_confidence = sum(result["confidence_scores"]) / len(result["confidence_scores"]) if result["confidence_scores"] else 0
        if avg_confidence < 0.5:
            result["parsing_notes"].append("Low confidence extraction - manual review recommended")
        if not result["drug_names"]:
            result["parsing_notes"].append("No drugs identified - check input text format")
        
        return result

# Additional utility functions for enhanced NLP processing
class AdvancedTextProcessor:
    """Enhanced text processing for medical prescriptions"""
    
    @staticmethod
    def preprocess_prescription_text(text: str) -> str:
        """Clean and preprocess prescription text"""
        # Remove common formatting issues
        text = re.sub(r'\s+', ' ', text)  # Multiple spaces
        text = re.sub(r'([a-zA-Z])(\d)', r'\1 \2', text)  # Add space between letters and numbers
        text = re.sub(r'(\d)([a-zA-Z])', r'\1 \2', text)  # Add space between numbers and letters
        
        # Common prescription abbreviations
        abbreviations = {
            'sig:': 'instructions:',
            'disp:': 'dispense:',
            'qty:': 'quantity:',
            'refills:': 'refills:',
            'po': 'by mouth',
            'bid': 'twice daily',
            'tid': 'three times daily',
            'qid': 'four times daily',
            'prn': 'as needed',
            'ac': 'before meals',
            'pc': 'after meals',
            'hs': 'at bedtime'
        }
        
        for abbrev, full_form in abbreviations.items():
            text = re.sub(r'\b' + re.escape(abbrev) + r'\b', full_form, text, flags=re.IGNORECASE)
        
        return text.strip()
    
    @staticmethod
    def extract_patient_info(text: str) -> Dict[str, Any]:
        """Extract patient information from prescription text"""
        patient_info = {}
        
        # Age extraction
        age_patterns = [
            r'age[:\s]*(\d+)',
            r'(\d+)\s*(?:years?|yr|y\.o\.)',
            r'age\s*(\d+)'
        ]
        
        for pattern in age_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                patient_info['age'] = int(match.group(1))
                break
        
        # Gender extraction
        gender_patterns = [
            r'\b(male|female|m|f)\b',
            r'gender[:\s]*(male|female|m|f)'
        ]
        
        for pattern in gender_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                gender = match.group(1).lower()
                patient_info['gender'] = 'male' if gender in ['male', 'm'] else 'female'
                break
        
        # Medical conditions extraction
        condition_patterns = [
            r'(?:diagnosis|dx|condition)[:\s]*([^.\n]+)',
            r'(?:history of|hx)[:\s]*([^.\n]+)',
            r'(?:allergies?)[:\s]*([^.\n]+)'
        ]
        
        conditions = []
        for pattern in condition_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                conditions.append(match.group(1).strip())
        
        if conditions:
            patient_info['medical_conditions'] = conditions
        
        return patient_info