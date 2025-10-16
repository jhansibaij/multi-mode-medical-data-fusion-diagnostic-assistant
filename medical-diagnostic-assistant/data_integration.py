class DataIntegrator:
    def __init__(self):
        self.patient_profiles = {}
    
    def create_patient_profile(self, patient_id, extracted_entities, structured_data):
        profile = {
            "patient_id": patient_id,
            "demographics": structured_data.get("demographics", {}),
            "lab_results": structured_data.get("lab_results", {}),
            "imaging_findings": {},
            "pathology_findings": {},
            "data_quality_score": 0.7
        }
        
        # Add extracted entities
        if "tumor_size_cm" in extracted_entities:
            profile["imaging_findings"]["tumor_size"] = extracted_entities["tumor_size_cm"]
        
        if "lymph_nodes_positive" in extracted_entities:
            profile["pathology_findings"]["lymph_nodes_positive"] = extracted_entities["lymph_nodes_positive"]
        
        if "mutations" in extracted_entities:
            profile["pathology_findings"]["mutations"] = extracted_entities["mutations"]
        
        self.patient_profiles[patient_id] = profile
        return profile
