"""
Quick status check for the Rising Stars Inventory Bot
"""

import os
import subprocess
import sys

def check_status():
    """Check the status of all components"""
    print("🔍 Rising Stars Inventory Bot - Status Check")
    print("=" * 50)
    
    # Check Python version
    print(f"✅ Python: {sys.version.split()[0]}")
    
    # Check if inventory.xlsx exists
    if os.path.exists("inventory.xlsx"):
        print("✅ inventory.xlsx: Found")
    else:
        print("❌ inventory.xlsx: Missing")
    
    # Check if inventory_summary.txt exists
    if os.path.exists("inventory_summary.txt"):
        print("✅ inventory_summary.txt: Found")
    else:
        print("❌ inventory_summary.txt: Missing")
    
    # Check Ollama
    try:
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True, timeout=5)
        if 'tinyllama' in result.stdout:
            print("✅ Ollama + TinyLlama: Ready")
        elif 'mistral' in result.stdout:
            print("⚠️  Ollama + Mistral: Available (but bot uses TinyLlama)")
        else:
            print("❌ Ollama: No models found")
    except:
        print("❌ Ollama: Not running or not installed")
    
    # Check if Streamlit is running
    try:
        import requests
        response = requests.get("http://localhost:8501", timeout=2)
        if response.status_code == 200:
            print("✅ Streamlit: Running at http://localhost:8501")
        else:
            print("❌ Streamlit: Not responding")
    except:
        print("❌ Streamlit: Not running")
    
    print("\n" + "=" * 50)
    print("📋 Next Steps:")
    print("1. If Streamlit is not running: streamlit run inventory_bot.py")
    print("2. Open your browser to: http://localhost:8501")
    print("3. Test the AI assistant with questions about your inventory")

if __name__ == "__main__":
    check_status()
