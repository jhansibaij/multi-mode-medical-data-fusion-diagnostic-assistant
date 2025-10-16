#!/usr/bin/env python3
import subprocess
import sys
import os

def install_requirements():
    """Install required Python packages"""
    print("Installing requirements...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    
    # Download spaCy models
    print("Downloading spaCy models...")
    try:
        subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_sci_sm"])
    except:
        print("Installing en_core_web_sm instead...")
        subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
    
    print("Setup completed successfully!")

if __name__ == "__main__":
    install_requirements()