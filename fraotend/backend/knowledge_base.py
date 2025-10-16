from typing import Dict, List, Any

class MedicalKnowledgeBase:
    def __init__(self):
        self.disease_criteria = self._load_disease_criteria()
        self.treatment_guidelines = self._load_treatment_guidelines()
        self.prognosis_factors = self._load_prognosis_factors()
    
    def _load_disease_criteria(self) -> Dict:
        """Load disease diagnostic criteria"""
        return {
            'lung_adenocarcinoma': {
                'required': ['histology_adenocarcinoma', 'lung_primary'],
                'supporting': ['EGFR_mutation', 'KRAS_mutation', 'smoking_history'],
                'exclusion': ['small_cell_histology', 'carcinoid_histology'],
                'confidence_threshold': 0.7
            },
            'lung_squamous_carcinoma': {
                'required': ['histology_squamous', 'lung_primary'],
                'supporting': ['smoking_history', 'central_tumor_location'],
                'exclusion': ['adenocarcinoma_histology'],
                'confidence_threshold': 0.7
            },
            'breast_cancer_er_positive': {
                'required': ['breast_primary', 'ER_positive'],
                'supporting': ['PR_positive', 'HER2_negative', 'postmenopausal'],
                'confidence_threshold': 0.8
            },
            'colorectal_cancer': {
                'required': ['colon_primary', 'adenocarcinoma_histology'],
                'supporting': ['KRAS_mutation', 'CEA_elevated', 'liver_metastasis'],
                'confidence_threshold': 0.75
            }
        }
    
    def _load_treatment_guidelines(self) -> Dict:
        """Load treatment guidelines"""
        return {
            'lung_adenocarcinoma_egfr_positive': {
                'first_line': 'Osimertinib',
                'alternatives': ['Erlotinib', 'Gefitinib', 'Afatinib'],
                'chemotherapy': 'Platinum-based doublet',
                'immunotherapy': 'PD-L1 ≥50%: Pembrolizumab monotherapy'
            },
            'lung_adenocarcinoma_egfr_negative': {
                'first_line': 'PD-L1 ≥50%: Pembrolizumab',
                'alternatives': ['Platinum-pemetrexed-pembrolizumab'],
                'maintenance': 'Pemetrexed ± pembrolizumab'
            },
            'breast_cancer_er_positive': {
                'first_line': 'Endocrine therapy ± CDK4/6 inhibitor',
                'alternatives': ['Tamoxifen', 'Aromatase inhibitors'],
                'chemotherapy': 'Anthracycline/taxane-based'
            }
        }
    
    def _load_prognosis_factors(self) -> Dict:
        """Load prognosis factors and scoring"""
        return {
            'negative_factors': [
                'distant_metastasis', 'high_tumor_grade', 'lymph_node_involvement',
                'large_tumor_size', 'elevated_LDH', 'poor_performance_status'
            ],
            'positive_factors': [
                'early_stage', 'targetable_mutation', 'good_response_to_treatment',
                'young_age', 'good_performance_status'
            ],
            'molecular_prognosis': {
                'EGFR_positive': 0.8,
                'ALK_positive': 0.75,
                'KRAS_positive': 0.4,
                'high_TMB': 0.7,
                'PD-L1_high': 0.65
            }
        }
    
    def get_disease_criteria(self, disease_name: str) -> Dict:
        """Get diagnostic criteria for a specific disease"""
        return self.disease_criteria.get(disease_name, {})
    
    def get_treatment_guidelines(self, disease_subtype: str) -> Dict:
        """Get treatment guidelines for disease subtype"""
        return self.treatment_guidelines.get(disease_subtype, {})
    
    def calculate_prognosis_score(self, patient_profile: Dict) -> float:
        """Calculate prognosis score based on multiple factors"""
        score = 0.5  # Base score
        factors = self.prognosis_factors
        
        # Evaluate negative factors
        negative_count = self._count_negative_factors(patient_profile, factors['negative_factors'])
        score -= negative_count * 0.1
        
        # Evaluate positive factors
        positive_count = self._count_positive_factors(patient_profile, factors['positive_factors'])
        score += positive_count * 0.1
        
        # Apply molecular prognosis modifiers
        molecular_score = self._calculate_molecular_prognosis(patient_profile, factors['molecular_prognosis'])
        score += molecular_score
        
        # Ensure score is between 0 and 1
        return max(0.1, min(0.9, score))
    
    def _count_negative_factors(self, profile: Dict, negative_factors: List[str]) -> int:
        """Count negative prognosis factors"""
        count = 0
        
        if profile.get('imaging_findings', {}).get('metastasis'):
            count += 1
        
        if profile.get('pathology_findings', {}).get('tumor_grade') in ['G3', 'high']:
            count += 1
        
        if profile.get('pathology_findings', {}).get('lymph_nodes_positive', 0) > 0:
            count += 1
        
        if profile.get('imaging_findings', {}).get('tumor_size', 0) > 5.0:
            count += 1
        
        lab_results = profile.get('lab_results', {})
        if lab_results.get('LDH', 0) > 500:
            count += 1
        
        return count
    
    def _count_positive_factors(self, profile: Dict, positive_factors: List[str]) -> int:
        """Count positive prognosis factors"""
        count = 0
        
        demographics = profile.get('demographics', {})
        if demographics.get('age', 100) < 65:
            count += 1
        
        genomic_findings = profile.get('genomic_findings', {})
        if genomic_findings.get('mutations'):
            count += 1
        
        return count
    
    def _calculate_molecular_prognosis(self, profile: Dict, molecular_prognosis: Dict) -> float:
        """Calculate molecular prognosis contribution"""
        score = 0.0
        genomic_findings = profile.get('genomic_findings', {})
        
        for mutation, modifier in molecular_prognosis.items():
            if mutation.replace('_positive', '') in genomic_findings.get('mutations', []):
                score += modifier - 0.5  # Center around 0
        
        return score / 5.0  # Normalize