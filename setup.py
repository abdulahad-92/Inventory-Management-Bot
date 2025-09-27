#!/usr/bin/env python3
"""
Setup script for the Enhanced Inventory Bot
This script sets up the project structure and installs dependencies
"""

import os
import sys
import subprocess
from pathlib import Path

def create_directories():
    """Create necessary directories"""
    directories = ['data', 'src', 'tests', 'docs', 'scripts', 'archives']
    
    print("📁 Creating directory structure...")
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"   ✅ Created {directory}/")
        else:
            print(f"   ⚠️  {directory}/ already exists")

def install_requirements():
    """Install Python requirements"""
    print("\n📦 Installing Python requirements...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True)
        print("✅ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False

def create_sample_data():
    """Create sample data if it doesn't exist"""
    print("\n📊 Creating sample data...")
    if not os.path.exists('data/inventory_realistic.xlsx'):
        try:
            subprocess.run([sys.executable, 'scripts/create_enhanced_sample_data.py'], 
                          check=True)
            print("✅ Sample data created successfully!")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to create sample data: {e}")
            return False
    else:
        print("   ⚠️  Sample data already exists")
    
    return True

def check_ollama():
    """Check Ollama installation"""
    print("\n🤖 Checking Ollama...")
    try:
        result = subprocess.run(['ollama', '--version'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ Ollama is installed")
            print("   💡 To start Ollama: ollama serve")
            print("   💡 To pull the model: ollama pull mistral")
            return True
        else:
            print("❌ Ollama is not working properly")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("❌ Ollama is not installed")
        print("   💡 Download from: https://ollama.ai")
        return False

def main():
    """Main setup function"""
    print("🌟 Rising Stars Enhanced Inventory Bot Setup")
    print("=" * 50)
    
    # Create directories
    create_directories()
    
    # Install requirements
    if not install_requirements():
        print("\n❌ Setup failed at requirements installation")
        return
    
    # Create sample data
    if not create_sample_data():
        print("\n❌ Setup failed at sample data creation")
        return
    
    # Check Ollama
    ollama_ok = check_ollama()
    
    print("\n" + "=" * 50)
    if ollama_ok:
        print("✅ Setup completed successfully!")
        print("\n🚀 To run the application:")
        print("   python run_app.py")
        print("   or")
        print("   run_app.bat (Windows)")
    else:
        print("⚠️  Setup completed with warnings!")
        print("\n🚀 To run the application:")
        print("   python run_app.py")
        print("   (AI features may not work without Ollama)")

if __name__ == "__main__":
    main()
