#!/usr/bin/env python3
"""
Main launcher script for the Enhanced Inventory Bot
This script handles the proper setup and launching of the application
"""

import os
import sys
import subprocess
from pathlib import Path

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    # Check if data directory exists
    if not os.path.exists('data'):
        print("❌ Data directory not found. Creating...")
        os.makedirs('data')
    
    # Check if inventory file exists
    if not os.path.exists('data/inventory_realistic.xlsx'):
        print("⚠️  inventory_realistic.xlsx not found in data/ folder")
        print("   Run: python scripts/create_enhanced_sample_data.py")
        return False
    
    # Check if requirements.txt exists
    if not os.path.exists('requirements.txt'):
        print("❌ requirements.txt not found")
        return False
    
    print("✅ All requirements met!")
    return True

def install_requirements():
    """Install Python requirements"""
    print("📦 Installing Python requirements...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True, capture_output=True, text=True)
        print("✅ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False

def check_ollama():
    """Check if Ollama is running"""
    print("🤖 Checking Ollama status...")
    try:
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ Ollama is running")
            return True
        else:
            print("⚠️  Ollama is not running. Please start it with: ollama serve")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("⚠️  Ollama is not installed or not running. Please install and start it.")
        return False

def main():
    """Main launcher function"""
    print("🌟 Rising Stars Enhanced Inventory Bot Launcher")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Requirements check failed. Please fix the issues above.")
        return
    
    # Install requirements
    if not install_requirements():
        print("\n❌ Failed to install requirements.")
        return
    
    # Check Ollama
    ollama_running = check_ollama()
    if not ollama_running:
        print("\n⚠️  Ollama is not running. The AI features may not work properly.")
        print("   Start Ollama with: ollama serve")
        print("   Then pull the model: ollama pull mistral")
    
    print("\n🚀 Starting the Enhanced Inventory Bot...")
    print("   The app will open in your browser at http://localhost:8501")
    print("   Press Ctrl+C to stop the application")
    print()
    
    # Launch the Streamlit app
    try:
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', 'src/inventory_bot_enhanced.py'])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Error launching application: {e}")

if __name__ == "__main__":
    main()
