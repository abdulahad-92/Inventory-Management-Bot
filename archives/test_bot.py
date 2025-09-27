"""
Test script for the inventory bot
Run this to verify the bot functionality before using the Streamlit interface
"""

import sys
import os
from inventory_bot import InventoryBot

def test_bot():
    """Test the inventory bot functionality"""
    print("🧪 Testing Rising Stars Inventory Bot...")
    print("=" * 50)
    
    # Initialize bot
    bot = InventoryBot()
    
    # Test 1: Load inventory data
    print("\n1️⃣ Testing data loading...")
    if bot.load_inventory_data("inventory.xlsx"):
        print("✅ Data loaded successfully")
        print(f"   📊 Loaded {len(bot.df)} items")
    else:
        print("❌ Failed to load data")
        return False
    
    # Test 2: Analyze inventory
    print("\n2️⃣ Testing inventory analysis...")
    analysis = bot.analyze_inventory()
    if analysis:
        print("✅ Analysis completed successfully")
        
        # Show low stock items
        low_stock = analysis['low_stock']
        print(f"   ⚠️  Low stock items: {len(low_stock)}")
        if not low_stock.empty:
            for _, item in low_stock.iterrows():
                print(f"      • {item['Item_Name']}: {item['Quantity']} units")
        
        # Show top sellers
        top_sellers = analysis['top_sellers']
        print(f"   🏆 Top sellers: {len(top_sellers)}")
        if not top_sellers.empty:
            for _, item in top_sellers.iterrows():
                print(f"      • {item['Item_Name']}: {item['Sales_Last_Week']} sales")
        
        # Show overdue restocks
        overdue = analysis['overdue_restocks']
        print(f"   🔄 Overdue restocks: {len(overdue)}")
        if not overdue.empty:
            for _, item in overdue.iterrows():
                print(f"      • {item['Item_Name']}")
    else:
        print("❌ Analysis failed")
        return False
    
    # Test 3: Generate summary
    print("\n3️⃣ Testing summary generation...")
    summary = bot.generate_analysis_summary(analysis)
    if summary:
        print("✅ Summary generated successfully")
        print(f"   📝 Summary length: {len(summary)} characters")
        print(f"   💾 Saved to: inventory_summary.txt")
    else:
        print("❌ Summary generation failed")
        return False
    
    # Test 4: Setup vector store
    print("\n4️⃣ Testing vector store setup...")
    if bot.setup_vector_store():
        print("✅ Vector store initialized")
    else:
        print("❌ Vector store setup failed")
        return False
    
    # Test 5: Setup QA chain
    print("\n5️⃣ Testing QA chain setup...")
    if bot.setup_qa_chain():
        print("✅ QA chain initialized")
    else:
        print("❌ QA chain setup failed")
        print("   💡 Make sure Ollama is running: ollama serve")
        return False
    
    # Test 6: Test queries
    print("\n6️⃣ Testing AI queries...")
    test_queries = [
        "Which items are low in stock?",
        "What are my top selling items?",
        "Which items need restocking?",
        "What categories perform best?"
    ]
    
    for query in test_queries:
        print(f"\n   🤖 Query: {query}")
        try:
            response = bot.query_inventory(query)
            print(f"   💬 Response: {response[:100]}...")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
    
    print("\n" + "=" * 50)
    print("🎉 Bot testing completed!")
    print("\n📋 Next steps:")
    print("   1. Run: streamlit run inventory_bot.py")
    print("   2. Open: http://localhost:8501")
    print("   3. Test the web interface")
    
    return True

if __name__ == "__main__":
    # Check if sample data exists
    if not os.path.exists("inventory.xlsx"):
        print("📁 Creating sample data...")
        import create_sample_data
        print("✅ Sample data created")
    
    # Run tests
    test_bot()
