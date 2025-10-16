from flask import Flask, request, jsonify
from flask_cors import CORS
import json

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return "Medical Diagnostic Assistant API is running!"

@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "healthy", "message": "API is working"})

@app.route("/api/test-nlp", methods=["POST"])
def test_nlp():
    try:
        from nlp_processor import MedicalNLPProcessor
        
        data = request.json
        text = data.get("text", "")
        
        processor = MedicalNLPProcessor()
        results = processor._process_pathology_text(text)
        
        return jsonify({
            "success": True,
            "input_text": text,
            "extracted_entities": results
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == "__main__":
    print("Starting Medical Diagnostic Assistant API...")
    app.run(debug=True, host="0.0.0.0", port=5000)
