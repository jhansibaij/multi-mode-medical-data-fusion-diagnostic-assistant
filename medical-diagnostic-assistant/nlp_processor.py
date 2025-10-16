import re
import spacy

class MedicalNLPProcessor:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            import subprocess
            import sys
            subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
            self.nlp = spacy.load("en_core_web_sm")
        
        self.regex_patterns = {
            "tumor_size": [
                r"tumor\s*(?:size|measurement)?\s*[:\-]?\s*([\d.]+)\s*cm",
                r"([\d.]+)\s*cm\s*(?:tumor|mass)"
            ],
            "lymph_nodes": [
                r"lymph\s*node[s]?\s*(?:involvement|positive)[:\-]?\s*(\d+)\s*\/\s*(\d+)",
                r"(\d+)\s*of\s*(\d+)\s*lymph\s*nodes"
            ],
            "mutations": [
                r"(EGFR|KRAS|BRAF|ALK|ROS1)\s*(?:mutation|positive)"
            ]
        }
    
    def _process_pathology_text(self, text: str):
        entities = {}
        
        # Extract tumor size
        for pattern in self.regex_patterns["tumor_size"]:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    entities["tumor_size_cm"] = float(match.group(1))
                except:
                    pass
        
        # Extract lymph nodes
        for pattern in self.regex_patterns["lymph_nodes"]:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    entities["lymph_nodes_positive"] = int(match.group(1))
                    entities["lymph_nodes_examined"] = int(match.group(2))
                except:
                    pass
        
        # Extract mutations
        for pattern in self.regex_patterns["mutations"]:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if "mutations" not in entities:
                    entities["mutations"] = []
                entities["mutations"].append(match.group(1))
        
        return entities
