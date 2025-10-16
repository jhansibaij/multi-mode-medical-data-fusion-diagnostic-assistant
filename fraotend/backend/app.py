from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
from datetime import datetime
import os

# Import modules
from nlp_processor import MedicalNLPProcessor
from data_integration import DataIntegrator
from reasoning_engine import DiagnosticReasoningEngine
from anomaly_detector import CrossModalAnomalyDetector
from knowledge_base import MedicalKnowledgeBase

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
app.config['UPLOAD_FOLDER'] = 'uploads/'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize components
nlp_processor = MedicalNLPProcessor()
data_integrator = DataIntegrator()
knowledge_base = MedicalKnowledgeBase()
reasoning_engine = DiagnosticReasoningEngine(knowledge_base)
anomaly_detector = CrossModalAnomalyDetector()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'components': {
            'nlp_processor': 'active',
            'data_integrator': 'active',
            'reasoning_engine': 'active',
            'anomaly_detector': 'active'
        }
    })

@app.route('/api/process-patient-data', methods=['POST'])
def process_patient_data():
    """Main endpoint to process all patient data and generate diagnostics"""
    try:
        data = request.json
        patient_id = data.get('patient_id')
        
        if not patient_id:
            return jsonify({'error': 'Patient ID is required'}), 400
        
        # Process unstructured data with NLP
        unstructured_data = data.get('unstructured_data', {})
        extracted_entities = nlp_processor.process_unstructured_data(unstructured_data)
        
        # Integrate with structured data
        structured_data = data.get('structured_data', {})
        patient_profile = data_integrator.create_patient_profile(
            patient_id, extracted_entities, structured_data
        )
        
        # Generate differential diagnoses
        diagnoses = reasoning_engine.generate_diagnoses(patient_profile)
        
        # Detect anomalies
        anomalies = anomaly_detector.detect_anomalies(patient_profile)
        
        # Generate prognosis
        prognosis = reasoning_engine.estimate_prognosis(patient_profile, diagnoses)
        
        # Generate treatment recommendations
        treatments = reasoning_engine.generate_treatment_recommendations(
            patient_profile, diagnoses[0] if diagnoses else None
        )
        
        response = {
            'patient_id': patient_id,
            'patient_profile': patient_profile,
            'extracted_entities': extracted_entities,
            'differential_diagnoses': diagnoses,
            'anomalies': anomalies,
            'prognosis': prognosis,
            'treatment_recommendations': treatments,
            'processing_timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"Successfully processed data for patient {patient_id}")
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error processing patient data: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload-file', methods=['POST'])
def upload_file():
    """Endpoint to handle file uploads"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        file_type = request.form.get('file_type', 'unknown')
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save file
        filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process based on file type
        if file_type == 'pathology':
            extracted_data = nlp_processor.process_pathology_report(filepath)
        elif file_type == 'radiology':
            extracted_data = nlp_processor.process_radiology_report(filepath)
        elif file_type == 'genomics':
            extracted_data = nlp_processor.process_genomic_report(filepath)
        else:
            extracted_data = nlp_processor.process_generic_text(filepath)
        
        return jsonify({
            'message': 'File processed successfully',
            'filename': filename,
            'file_type': file_type,
            'extracted_data': extracted_data
        })
        
    except Exception as e:
        logger.error(f"Error processing file: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/patient/<patient_id>', methods=['GET'])
def get_patient_data(patient_id):
    """Get processed data for a specific patient"""
    # In a real application, this would fetch from database
    # For demo, return sample data
    sample_data = {
        'patient_id': patient_id,
        'profile': data_integrator.get_patient_profile(patient_id),
        'diagnoses': reasoning_engine.get_patient_diagnoses(patient_id),
        'anomalies': anomaly_detector.get_patient_anomalies(patient_id)
    }
    return jsonify(sample_data)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)