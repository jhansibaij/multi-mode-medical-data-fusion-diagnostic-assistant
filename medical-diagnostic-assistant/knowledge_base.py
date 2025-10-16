class MedicalKnowledgeBase:
    def __init__(self):
        self.disease_criteria = {
            "lung_adenocarcinoma": {
                "required": ["histology_adenocarcinoma", "lung_primary"],
                "confidence_threshold": 0.7
            }
        }
    
    def get_disease_criteria(self, disease_name):
        return self.disease_criteria.get(disease_name, {})
