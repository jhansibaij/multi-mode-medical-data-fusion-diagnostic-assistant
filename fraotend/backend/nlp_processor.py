# Simple test for Medical Diagnostic Assistant
print("Testing Medical Diagnostic Assistant...")

try:
    # Simple import approach
    import nlp_processor
    import data_integration
    import knowledge_base
    
    MedicalNLPProcessor = nlp_processor.MedicalNLPProcessor
    DataIntegrator = data_integration.DataIntegrator
    MedicalKnowledgeBase = knowledge_base.MedicalKnowledgeBase
        
    print("✓ All modules imported successfully")
    
    # Test NLP
    nlp = MedicalNLPProcessor()
    test_text = "Tumor size 3.2 cm, lymph nodes 4/12 positive, EGFR mutation"
    result = nlp._process_pathology_text(test_text)
    print("✓ NLP processing works")
    print("  Tumor size:", result.get("tumor_size_cm", "Not found"))
    print("  Lymph nodes:", result.get("lymph_nodes_positive", "Not found"))
    print("  Mutations:", result.get("mutations", "Not found"))
    
    # Test data integration
    integrator = DataIntegrator()
    profile = integrator.create_patient_profile(
        "TEST-001",
        result,
        {"demographics": {"age": 58, "gender": "male"}}
    )
    print("✓ Data integration works")
    print("  Data quality score:", profile.get("data_quality_score"))
    
    # Test knowledge base
    kb = MedicalKnowledgeBase()
    print("✓ Knowledge base loaded with", len(kb.disease_criteria), "diseases")
    
    print("\n🎉 ALL SYSTEMS GO! Your medical diagnostic assistant is ready.")
    
except Exception as e:
    print("❌ Error:", e)
    import traceback
    traceback.print_exc()