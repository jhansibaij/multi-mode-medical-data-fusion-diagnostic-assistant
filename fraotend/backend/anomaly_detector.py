from typing import Dict, List, Any

class CrossModalAnomalyDetector:
    def __init__(self):
        self.anomaly_rules = self._load_anomaly_rules()
    
    def _load_anomaly_rules(self) -> List[Dict]:
        """Load rules for detecting cross-modal anomalies"""
        return [
            {
                'name': 'growth_pattern_inconsistency',
                'description': 'Pathology describes aggressive tumor but genomic profile suggests indolent subtype',
                'condition': lambda p: (
                    p.get('pathology_findings', {}).get('tumor_grade') in ['G3', 'high'] and
                    any(mutation in p.get('genomic_findings', {}).get('mutations', []) 
                        for mutation in ['KRAS', 'EGFR', 'ALK']) and
                    p.get('pathology_findings', {}).get('lymph_nodes_positive', 0) < 3
                ),
                'severity': 'high',
                'modalities_involved': ['pathology', 'genomics']
            },
            {
                'name': 'biomarker_mismatch',
                'description': 'High PD-L1 expression but low tumor mutation burden',
                'condition': lambda p: (
                    float(p.get('pathology_findings', {}).get('biomarkers', {}).get('PD-L1', '0').replace('%', '')) >= 50 and
                    len(p.get('genomic_findings', {}).get('mutations', [])) < 10
                ),
                'severity': 'medium',
                'modalities_involved': ['pathology', 'genomics']
            },
            {
                'name': 'lab_value_discrepancy',
                'description': 'Elevated LDH but normal inflammatory markers',
                'condition': lambda p: (
                    p.get('lab_results', {}).get('LDH', 0) > 500 and
                    p.get('lab_results', {}).get('CRP', 0) < 5 and
                    p.get('lab_results', {}).get('ESR', 0) < 20
                ),
                'severity': 'low',
                'modalities_involved': ['lab_results']
            },
            {
                'name': 'imaging_pathology_size_mismatch',
                'description': 'Significant difference between imaging and pathology tumor size',
                'condition': lambda p: (
                    abs(p.get('imaging_findings', {}).get('tumor_size', 0) - 
                        p.get('pathology_findings', {}).get('tumor_size', 0)) > 2.0
                ),
                'severity': 'medium',
                'modalities_involved': ['imaging', 'pathology']
            },
            {
                'name': 'mutation_treatment_mismatch',
                'description': 'Targetable mutation present but not reflected in treatment plan',
                'condition': lambda p: (
                    any(mutation in p.get('genomic_findings', {}).get('mutations', [])
                        for mutation in ['EGFR', 'ALK', 'ROS1', 'BRAF']) and
                    not any(treatment in str(p.get('clinical_observations', {}).get('previous_treatments', []))
                        for treatment in ['osimertinib', 'alectinib', 'crizotinib', 'dabrafenib'])
                ),
                'severity': 'high',
                'modalities_involved': ['genomics', 'clinical']
            },
            {
                'name': 'rapid_growth_normal_markers',
                'description': 'Clinical notes indicate rapid progression but tumor markers are normal',
                'condition': lambda p: (
                    any(keyword in str(p.get('clinical_observations', {}).get('symptoms', [])).lower()
                        for keyword in ['rapid', 'progressive', 'growing', 'enlarging']) and
                    p.get('lab_results', {}).get('CEA', 0) < 5 and
                    p.get('lab_results', {}).get('CA19-9', 0) < 37
                ),
                'severity': 'medium',
                'modalities_involved': ['clinical', 'lab_results']
            },
            {
                'name': 'metastasis_without_primary',
                'description': 'Metastasis reported but no clear primary tumor identified',
                'condition': lambda p: (
                    len(p.get('imaging_findings', {}).get('metastasis_sites', [])) > 0 and
                    not p.get('imaging_findings', {}).get('primary_site_identified', True)
                ),
                'severity': 'high',
                'modalities_involved': ['imaging']
            },
            {
                'name': 'contradictory_biomarkers',
                'description': 'Contradictory biomarker results across different tests',
                'condition': lambda p: (
                    p.get('pathology_findings', {}).get('biomarkers', {}).get('HER2', '') == 'positive' and
                    p.get('genomic_findings', {}).get('HER2_amplification', False) == False
                ),
                'severity': 'high',
                'modalities_involved': ['pathology', 'genomics']
            }
        ]
    
    def detect_anomalies(self, patient_profile: Dict) -> List[Dict]:
        """Detect anomalies across different data modalities"""
        anomalies = []
        
        for rule in self.anomaly_rules:
            try:
                if rule['condition'](patient_profile):
                    anomaly = {
                        'type': rule['name'],
                        'description': rule['description'],
                        'severity': rule['severity'],
                        'modalities_involved': rule['modalities_involved'],
                        'confidence': self._calculate_anomaly_confidence(patient_profile, rule),
                        'suggested_actions': self._get_suggested_actions(rule['name'])
                    }
                    anomalies.append(anomaly)
            except Exception as e:
                # Log error but continue with other rules
                print(f"Error evaluating rule {rule['name']}: {e}")
                continue
        
        # Sort by severity (high first) and confidence
        severity_order = {'high': 3, 'medium': 2, 'low': 1}
        anomalies.sort(key=lambda x: (severity_order[x['severity']], x['confidence']), reverse=True)
        
        return anomalies
    
    def _calculate_anomaly_confidence(self, patient_profile: Dict, rule: Dict) -> float:
        """Calculate confidence level for detected anomaly"""
        base_confidence = 0.7  # Base confidence
        
        # Increase confidence based on data completeness
        data_quality = patient_profile.get('data_quality_score', 0.5)
        base_confidence += (data_quality - 0.5) * 0.3
        
        # Adjust based on severity (higher severity anomalies get confidence boost)
        severity_boost = {'high': 0.15, 'medium': 0.05, 'low': 0.0}
        base_confidence += severity_boost.get(rule['severity'], 0.0)
        
        # Ensure confidence is within bounds
        return max(0.3, min(0.95, base_confidence))
    
    def _get_suggested_actions(self, anomaly_type: str) -> List[str]:
        """Get suggested actions for addressing the anomaly"""
        actions_map = {
            'growth_pattern_inconsistency': [
                "Review pathology slides with senior pathologist",
                "Consider additional genomic testing for subclonal mutations",
                "Repeat imaging in shorter interval to assess actual growth rate"
            ],
            'biomarker_mismatch': [
                "Verify PD-L1 testing methodology and sample adequacy",
                "Consider whole exome sequencing for accurate TMB calculation",
                "Discuss immunotherapy benefit with tumor board"
            ],
            'lab_value_discrepancy': [
                "Repeat LDH test to confirm elevation",
                "Check for hemolysis or other pre-analytical factors",
                "Consider additional inflammatory markers (IL-6, ferritin)"
            ],
            'imaging_pathology_size_mismatch': [
                "Review imaging and pathology reports for measurement discrepancies",
                "Consider tumor shrinkage between imaging and surgery",
                "Verify sampling adequacy in pathology"
            ],
            'mutation_treatment_mismatch': [
                "Review treatment guidelines for detected mutations",
                "Consider targeted therapy consultation",
                "Verify mutation testing coverage and sensitivity"
            ],
            'rapid_growth_normal_markers': [
                "Consider alternative tumor markers or imaging modalities",
                "Evaluate for non-malignant causes of symptoms",
                "Short-interval follow-up imaging recommended"
            ],
            'metastasis_without_primary': [
                "Consider comprehensive imaging (PET-CT)",
                "Review pathology for occult primary features",
                "Molecular profiling to identify tissue of origin"
            ],
            'contradictory_biomarkers': [
                "Repeat HER2 testing with alternative methodology",
                "Review testing platforms and thresholds",
                "Consider FISH confirmation for HER2 status"
            ]
        }
        
        return actions_map.get(anomaly_type, ["Review all relevant data sources for consistency"])
    
    def get_anomaly_summary(self, anomalies: List[Dict]) -> Dict:
        """Generate summary statistics for detected anomalies"""
        severity_counts = {'high': 0, 'medium': 0, 'low': 0}
        modality_impact = {}
        
        for anomaly in anomalies:
            severity = anomaly['severity']
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            
            for modality in anomaly['modalities_involved']:
                modality_impact[modality] = modality_impact.get(modality, 0) + 1
        
        return {
            'total_anomalies': len(anomalies),
            'severity_breakdown': severity_counts,
            'modality_impact': modality_impact,
            'highest_severity': max(severity_counts.keys(), key=lambda x: severity_counts[x], default='none'),
            'data_consistency_score': self._calculate_consistency_score(anomalies)
        }
    
    def _calculate_consistency_score(self, anomalies: List[Dict]) -> float:
        """Calculate overall data consistency score (0-1)"""
        if not anomalies:
            return 1.0
        
        # More severe anomalies indicate worse consistency
        severity_weights = {'high': 0.7, 'medium': 0.3, 'low': 0.1}
        total_weight = sum(severity_weights.get(a['severity'], 0.1) for a in anomalies)
        
        # Normalize to 0-1 scale (inverted - higher score means better consistency)
        consistency = max(0.0, 1.0 - (total_weight / (len(anomalies) * 0.7)))
        return round(consistency, 2)
    
    def validate_data_consistency(self, patient_profile: Dict) -> Dict:
        """Comprehensive data consistency validation"""
        anomalies = self.detect_anomalies(patient_profile)
        summary = self.get_anomaly_summary(anomalies)
        
        return {
            'anomalies_detected': anomalies,
            'summary': summary,
            'overall_consistency': 'high' if summary['data_consistency_score'] >= 0.8 else 
                                  'medium' if summary['data_consistency_score'] >= 0.5 else 'low',
            'recommendations': self._generate_consistency_recommendations(summary)
        }
    
    def _generate_consistency_recommendations(self, summary: Dict) -> List[str]:
        """Generate recommendations for improving data consistency"""
        recommendations = []
        
        if summary['total_anomalies'] > 0:
            recommendations.append(f"Address {summary['total_anomalies']} identified data inconsistencies")
            
            if summary['severity_breakdown'].get('high', 0) > 0:
                recommendations.append("Prioritize resolving high-severity inconsistencies affecting clinical decisions")
            
            if len(summary['modality_impact']) > 1:
                recommendations.append("Improve integration between affected modalities: " + 
                                     ", ".join(summary['modality_impact'].keys()))
        
        if summary['data_consistency_score'] < 0.7:
            recommendations.append("Consider additional testing to resolve data discrepancies")
            recommendations.append("Multidisciplinary review recommended for complex cases")
        
        return recommendations if recommendations else ["Data consistency is satisfactory"]
    
    def get_patient_anomalies(self, patient_id: str) -> List[Dict]:
        """Retrieve anomalies for a specific patient (placeholder implementation)"""
        # In real implementation, this would fetch from database
        # For demo purposes, return empty list
        return []