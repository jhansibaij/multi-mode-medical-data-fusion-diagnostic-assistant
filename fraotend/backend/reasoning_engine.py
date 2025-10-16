from typing import Dict, List, Any
from knowledge_base import MedicalKnowledgeBase

class DiagnosticReasoningEngine:
    def __init__(self, knowledge_base: MedicalKnowledgeBase):
        self.kb = knowledge_base
    
    def generate_diagnoses(self, patient_profile: Dict) -> List[Dict]:
        """Generate ranked list of differential diagnoses"""
        candidate_diagnoses = []
        
        # Evaluate against all known disease criteria
        for disease_name, criteria in self.kb.disease_criteria.items():
            confidence = self._evaluate_disease_criteria(patient_profile, criteria)
            
            if confidence >= criteria['confidence_threshold']:
                candidate_diagnoses.append({
                    'disease_name': disease_name,
                    'confidence': confidence,
                    'supporting_evidence': self._get_supporting_evidence(patient_profile, criteria),
                    'contradicting_evidence': self._get_contradicting_evidence(patient_profile, criteria),
                    'diagnostic_criteria_met': self._get_met_criteria(patient_profile, criteria)
                })
        
        # Sort by confidence
        candidate_diagnoses.sort(key=lambda x: x['confidence'], reverse=True)
        return candidate_diagnoses
    
    def _evaluate_disease_criteria(self, profile: Dict, criteria: Dict) -> float:
        """Evaluate how well patient profile matches disease criteria"""
        score = 0.0
        max_score = 0.0
        
        # Check required criteria
        required_met = 0
        for criterion in criteria.get('required', []):
            max_score += 1.0
            if self._check_criterion(profile, criterion):
                score += 1.0
                required_met += 1
        
        # All required criteria must be met
        if required_met < len(criteria.get('required', [])):
            return 0.0
        
        # Check supporting criteria
        for criterion in criteria.get('supporting', []):
            max_score += 0.5
            if self._check_criterion(profile, criterion):
                score += 0.5
        
        # Penalize for exclusion criteria
        for criterion in criteria.get('exclusion', []):
            if self._check_criterion(profile, criterion):
                score -= 1.0
        
        # Calculate final confidence
        if max_score > 0:
            confidence = max(0.0, score / max_score)
        else:
            confidence = 0.0
        
        return round(confidence, 2)
    
    def _check_criterion(self, profile: Dict, criterion: str) -> bool:
        """Check if a specific criterion is met"""
        # This is a simplified implementation
        # In practice, this would involve complex medical logic
        
        if criterion == 'histology_adenocarcinoma':
            pathology = profile.get('pathology_findings', {})
            return any('adenocarcinoma' in str(v).lower() 
                      for v in pathology.values() if isinstance(v, str))
        
        elif criterion == 'lung_primary':
            imaging = profile.get('imaging_findings', {})
            return 'lung' in str(imaging.get('involved_anatomy', [])).lower()
        
        elif criterion == 'EGFR_mutation':
            genomic = profile.get('genomic_findings', {})
            return 'EGFR' in genomic.get('mutations', [])
        
        elif criterion == 'ER_positive':
            pathology = profile.get('pathology_findings', {})
            biomarkers = pathology.get('biomarkers', {})
            return 'ER' in str(biomarkers).upper()
        
        # Add more criteria checks as needed
        return False
    
    def _get_supporting_evidence(self, profile: Dict, criteria: Dict) -> List[str]:
        """Extract supporting evidence from patient profile"""
        evidence = []
        
        for criterion in criteria.get('supporting', []):
            if self._check_criterion(profile, criterion):
                evidence.append(f"Positive for {criterion}")
        
        return evidence
    
    def _get_contradicting_evidence(self, profile: Dict, criteria: Dict) -> List[str]:
        """Extract contradicting evidence from patient profile"""
        evidence = []
        
        for criterion in criteria.get('exclusion', []):
            if self._check_criterion(profile, criterion):
                evidence.append(f"Positive for exclusion criterion: {criterion}")
        
        return evidence
    
    def _get_met_criteria(self, profile: Dict, criteria: Dict) -> Dict:
        """Get detailed criteria matching information"""
        met_criteria = {
            'required': [],
            'supporting': [],
            'exclusion': []
        }
        
        for criterion in criteria.get('required', []):
            if self._check_criterion(profile, criterion):
                met_criteria['required'].append(criterion)
        
        for criterion in criteria.get('supporting', []):
            if self._check_criterion(profile, criterion):
                met_criteria['supporting'].append(criterion)
        
        for criterion in criteria.get('exclusion', []):
            if self._check_criterion(profile, criterion):
                met_criteria['exclusion'].append(criterion)
        
        return met_criteria
    
    def estimate_prognosis(self, patient_profile: Dict, diagnoses: List[Dict]) -> Dict:
        """Estimate patient prognosis"""
        if not diagnoses:
            return {'overall_score': 0.5, 'factors': [], 'risk_category': 'unknown'}
        
        # Use the primary diagnosis for prognosis estimation
        primary_diagnosis = diagnoses[0]
        prognosis_score = self.kb.calculate_prognosis_score(patient_profile)
        
        # Determine risk category
        if prognosis_score >= 0.7:
            risk_category = 'favorable'
        elif prognosis_score >= 0.4:
            risk_category = 'intermediate'
        else:
            risk_category = 'poor'
        
        prognosis = {
            'overall_score': prognosis_score,
            'risk_category': risk_category,
            'one_year_survival_probability': prognosis_score,
            'factors': self._get_prognosis_factors(patient_profile),
            'primary_diagnosis': primary_diagnosis['disease_name']
        }
        
        return prognosis
    
    def _get_prognosis_factors(self, profile: Dict) -> List[str]:
        """Extract key prognosis factors"""
        factors = []
        
        if profile.get('imaging_findings', {}).get('metastasis'):
            factors.append("Presence of distant metastasis")
        
        if profile.get('pathology_findings', {}).get('tumor_grade') in ['G3', 'high']:
            factors.append("High tumor grade")
        
        genomic = profile.get('genomic_findings', {})
        if 'EGFR' in genomic.get('mutations', []):
            factors.append("EGFR mutation - favorable for targeted therapy")
        
        return factors
    
    def generate_treatment_recommendations(self, patient_profile: Dict, 
                                        primary_diagnosis: Dict) -> List[Dict]:
        """Generate treatment recommendations based on diagnosis and profile"""
        if not primary_diagnosis:
            return []
        
        disease_name = primary_diagnosis['disease_name']
        recommendations = []
        
        # Get base treatment guidelines
        guidelines = self.kb.get_treatment_guidelines(disease_name)
        
        if guidelines:
            recommendations.append({
                'category': 'First Line',
                'treatments': [guidelines['first_line']] if isinstance(guidelines['first_line'], str) else guidelines['first_line'],
                'evidence_level': 'Guideline-based',
                'rationale': 'Standard first-line treatment per clinical guidelines'
            })
            
            if 'alternatives' in guidelines:
                recommendations.append({
                    'category': 'Alternative Options',
                    'treatments': guidelines['alternatives'],
                    'evidence_level': 'Guideline-based',
                    'rationale': 'Alternative first-line options'
                })
        
        # Add personalized recommendations based on molecular profile
        personalized_treatments = self._get_personalized_treatments(patient_profile, disease_name)
        if personalized_treatments:
            recommendations.extend(personalized_treatments)
        
        return recommendations
    
    def _get_personalized_treatments(self, profile: Dict, disease_name: str) -> List[Dict]:
        """Generate personalized treatment recommendations"""
        personalized = []
        genomic = profile.get('genomic_findings', {})
        
        mutations = genomic.get('mutations', [])
        
        if 'EGFR' in mutations and 'lung' in disease_name:
            personalized.append({
                'category': 'Targeted Therapy',
                'treatments': ['Osimertinib', 'Erlotinib', 'Gefitinib'],
                'evidence_level': 'Level 1',
                'rationale': 'EGFR mutation positive - targeted therapy indicated'
            })
        
        if 'ALK' in mutations and 'lung' in disease_name:
            personalized.append({
                'category': 'Targeted Therapy',
                'treatments': ['Alectinib', 'Crizotinib', 'Ceritinib'],
                'evidence_level': 'Level 1',
                'rationale': 'ALK rearrangement - ALK inhibitor therapy indicated'
            })
        
        # Check for immunotherapy eligibility
        pathology = profile.get('pathology_findings', {})
        biomarkers = pathology.get('biomarkers', {})
        
        if biomarkers.get('PD-L1', 0) >= 50:
            personalized.append({
                'category': 'Immunotherapy',
                'treatments': ['Pembrolizumab'],
                'evidence_level': 'Level 1',
                'rationale': 'High PD-L1 expression - immunotherapy likely beneficial'
            })
        
        return personalized
    
    def get_patient_diagnoses(self, patient_id: str) -> List[Dict]:
        """Retrieve diagnoses for a patient (placeholder implementation)"""
        # In real implementation, this would fetch from database
        return []