print("Testing if Python works...")
print("✓ Basic Python is working!")

try:
    # Try to import our modules
    import nlp_processor
    import data_integration 
    import knowledge_base
    print("✓ All modules imported successfully!")
    
    # Test basic functionality
    nlp = nlp_processor.MedicalNLPProcessor()
    result = nlp._process_pathology_text("Tumor size 3.2 cm")
    print("✓ NLP processing works!")
    print("Result:", result)
    
except Exception as e:
    print("Error:", e)
    import traceback
    traceback.print_exc()
