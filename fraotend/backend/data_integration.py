from typing import Dict, List, Any
from datetime import datetime
import json

class DataIntegrator:
    def __init__(self):
        self.patient_profiles = {}
    
    def create_patient_profile(self, patient_id: str, 
                             extracted_entities: Dict, 
                             structured_data: Dict) -> Dict:
        """Create unified patient profile from all data sources"""
        
        profile = {
            'patient_id': patient_id,
            'demographics': structured_data.get('demographics', {}),
            'vital_signs': structured_data.get('vital_signs', {}),
            'lab_results': structured_data.get('lab_results', {}),
            'imaging_findings': self._extract_imaging_data(extracted_entities),
            'pathology_findings': self._extract_pathology_data(extracted_entities),
            'genomic_findings': self._extract_genomic_data(extracted_entities),
            'clinical_observations': self._extract_clinical_data(extracted_entities),
            'integration_timestamp': datetime.now().isoformat(),
            'data_quality_score': self._calculate_data_quality(extracted_entities, structured_data)
        }
        
        # Store profile
        self.patient_profiles[patient_id] = profile
        return profile
    
    def _extract_imaging_data(self, entities: Dict) -> Dict:
        """Extract imaging-related data"""
        imaging_data = {}
        
        if 'tumor_size_cm' in entities:
            imaging_data['tumor_size'] = entities['tumor_size_cm']
        
        if 'metastasis_sites' in entities:
            imaging_data['metastasis'] = entities['metastasis_sites']
        
        # Extract from NLP entities
        if 'anatomy' in entities:
            imaging_data['involved_anatomy'] = entities['anatomy']
        
        return imaging_data
    
    def _extract_pathology_data(self, entities: Dict) -> Dict:
        """Extract pathology-related data"""
        pathology_data = {}
        
        if 'tumor_grade' in entities:
            pathology_data['tumor_grade'] = entities['tumor_grade']
        
        if 'lymph_nodes_positive' in entities:
            pathology_data['lymph_nodes_positive'] = entities['lymph_nodes_positive']
            pathology_data['lymph_nodes_examined'] = entities.get('lymph_nodes_examined', 0)
        
        # Extract biomarkers
        biomarkers = {k: v for k, v in entities.items() if k.startswith('biomarker_')}
        if biomarkers:
            pathology_data['biomarkers'] = biomarkers
        
        # Extract from NLP entities
        if 'disease' in entities:
            pathology_data['histological_type'] = entities['disease']
        
        return pathology_data
    
    def _extract_genomic_data(self, entities: Dict) -> Dict:
        """Extract genomic-related data"""
        genomic_data = {}
        
        if 'mutations' in entities:
            genomic_data['mutations'] = entities['mutations']
        
        # Calculate tumor mutation burden if possible
        if 'mutations' in entities and len(entities['mutations']) > 5:
            genomic_data['tmb_high'] = True
        
        return genomic_data
    
    def _extract_clinical_data(self, entities: Dict) -> Dict:
        """Extract clinical observations"""
        clinical_data = {}
        
        if 'symptom' in entities:
            clinical_data['symptoms'] = entities['symptom']
        
        if 'treatment' in entities:
            clinical_data['previous_treatments'] = entities['treatment']
        
        return clinical_data
    
    def _calculate_data_quality(self, extracted_entities: Dict, structured_data: Dict) -> float:
        """Calculate data quality score (0-1)"""
        score = 0.0
        total_metrics = 0
        
        # Check for key data points
        key_metrics = [
            'tumor_size_cm' in extracted_entities,
            'tumor_grade' in extracted_entities,
            len(structured_data.get('lab_results', {})) > 0,
            len(extracted_entities.get('mutations', [])) > 0
        ]
        
        score = sum(key_metrics) / len(key_metrics)
        return round(score, 2)
    
    def get_patient_profile(self, patient_id: str) -> Dict:
        """Retrieve patient profile"""
        return self.patient_profiles.get(patient_id, {})
    
    def update_patient_data(self, patient_id: str, new_data: Dict, data_type: str):
        """Update patient data with new information"""
        if patient_id not in self.patient_profiles:
            self.patient_profiles[patient_id] = {}
        
        profile = self.patient_profiles[patient_id]
        
        if data_type == 'imaging':
            profile['imaging_findings'].update(new_data)
        elif data_type == 'pathology':
            profile['pathology_findings'].update(new_data)
        elif data_type == 'genomic':
            profile['genomic_findings'].update(new_data)
        elif data_type == 'lab':
            profile['lab_results'].update(new_data)
        
        profile['last_updated'] = datetime.now().isoformat()