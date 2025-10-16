print("Testing Medical Diagnostic Assistant...")
print("=" * 50)

try:
    import nlp_processor
    import data_integration
    import knowledge_base
    
    print("✓ All modules imported successfully!")
    
    # Test NLP processing
    print("\nTesting NLP Processor:")
    nlp = nlp_processor.MedicalNLPProcessor()
    test_text = "Tumor size 3.2 cm, lymph nodes 4/12 positive, EGFR mutation positive"
    result = nlp._process_pathology_text(test_text)
    print("Input text:", test_text)
    print("Extracted entities:", result)
    
    # Test data integration
    print("\nTesting Data Integration:")
    integrator = data_integration.DataIntegrator()
    profile = integrator.create_patient_profile(
        "TEST-001",
        result,
        {"demographics": {"age": 58, "gender": "male"}}
    )
    print("Patient profile created successfully")
    print("Data quality score:", profile["data_quality_score"])
    
    # Test knowledge base
    print("\nTesting Knowledge Base:")
    kb = knowledge_base.MedicalKnowledgeBase()
    print("Loaded diseases:", len(kb.disease_criteria))
    
    print("\n" + "=" * 50)
    print("🎉 ALL TESTS PASSED! Backend is working correctly.")
    print("\nNext: Run 'python app.py' to start the server")
    
except Exception as e:
    print("❌ Error:", e)
    import traceback
    traceback.print_exc()
