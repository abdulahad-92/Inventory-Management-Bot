"""
Test script for the enhanced inventory bot
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
from inventory_bot_enhanced import EnhancedInventoryBot

def test_enhanced_bot():
    """Test the enhanced inventory bot functionality"""
    print("🧪 Testing Enhanced Rising Stars Inventory Bot...")
    print("=" * 60)
    
    # Initialize bot
    bot = EnhancedInventoryBot()
    
    # Test 1: Load inventory data
    print("\n1️⃣ Testing enhanced data loading...")
    if bot.load_inventory_data("../data/inventory_realistic.xlsx"):
        print("✅ Enhanced data loaded successfully")
        print(f"   📊 Loaded {len(bot.df)} items")
        print(f"   📋 Columns: {list(bot.df.columns)}")
    else:
        print("❌ Failed to load enhanced data")
        return False
    
    # Test 2: Enhanced analysis
    print("\n2️⃣ Testing enhanced inventory analysis...")
    analysis = bot.analyze_inventory()
    if analysis:
        print("✅ Enhanced analysis completed successfully")
        
        # Test profit margins
        low_margin = analysis['low_margin_items']
        print(f"   💰 Low margin items: {len(low_margin)}")
        if not low_margin.empty:
            for _, item in low_margin.head(3).iterrows():
                print(f"      • {item['Item_Name']}: {item['Profit_Margin']:.1f}% margin")
        
        # Test custom stock alerts
        custom_alerts = analysis['custom_stock_alerts']
        print(f"   📦 Custom stock alerts: {len(custom_alerts)}")
        if not custom_alerts.empty:
            for _, item in custom_alerts.head(3).iterrows():
                print(f"      • {item['Item_Name']}: {item['Quantity']} < {item['Min_Stock_Level']}")
        
        # Test customer insights
        customer_insights = analysis['customer_insights']
        print(f"   👥 Customer insights: {len(customer_insights)}")
        if not customer_insights.empty:
            for customer_type in customer_insights['Customer_Type'].unique():
                type_data = customer_insights[customer_insights['Customer_Type'] == customer_type]
                print(f"      • {customer_type}: {len(type_data)} top items")
        
        # Test quality alerts
        quality_alerts = analysis['quality_alerts']
        print(f"   🔍 Quality alerts: {len(quality_alerts)}")
        if not quality_alerts.empty:
            for _, item in quality_alerts.head(3).iterrows():
                print(f"      • {item['Item_Name']}: {item['Returns_Last_Month']} returns")
        
        # Test expiration alerts
        expiring_soon, urgent_expiration = analysis['expiration_alerts'], analysis['urgent_expiration']
        print(f"   ⏰ Expiration alerts: {len(expiring_soon)}")
        print(f"   🚨 Urgent expiration: {len(urgent_expiration)}")
        if not urgent_expiration.empty:
            for _, item in urgent_expiration.iterrows():
                print(f"      • {item['Item_Name']}: ${item['Suggested_Markdown_Price']:.2f}")
        
        # Test shelf space analysis
        large_items = analysis['large_items']
        print(f"   📦 Large items: {len(large_items)}")
        if not large_items.empty:
            for _, item in large_items.iterrows():
                print(f"      • {item['Item_Name']}: {item['Dimensions']} ({item['Volume']:.0f} in³)")
    else:
        print("❌ Enhanced analysis failed")
        return False
    
    # Test 3: Generate summary
    print("\n3️⃣ Testing enhanced summary generation...")
    summary = bot.generate_analysis_summary(analysis)
    if summary:
        print("✅ Enhanced summary generated successfully")
        print(f"   📝 Summary length: {len(summary)} characters")
        print(f"   💾 Saved to: inventory_summary.txt")
    else:
        print("❌ Enhanced summary generation failed")
        return False
    
    # Test 4: Setup vector store
    print("\n4️⃣ Testing vector store setup...")
    if bot.setup_vector_store():
        print("✅ Vector store initialized")
    else:
        print("❌ Vector store setup failed")
        return False
    
    # Test 5: Setup QA chain
    print("\n5️⃣ Testing enhanced QA chain setup...")
    if bot.setup_qa_chain():
        print("✅ Enhanced QA chain initialized")
    else:
        print("❌ Enhanced QA chain setup failed")
        print("   💡 Make sure Ollama is running: ollama serve")
        return False
    
    # Test 6: Test enhanced queries
    print("\n6️⃣ Testing enhanced AI queries...")
    test_queries = [
        "Which items have low profit margins?",
        "Show me items expiring soon",
        "What are popular items for families?",
        "Which items have quality issues?",
        "What are my large items that need more shelf space?"
    ]
    
    for query in test_queries:
        print(f"\n   🤖 Query: {query}")
        try:
            response = bot.query_inventory(query)
            print(f"   💬 Response: {response[:100]}...")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
    
    print("\n" + "=" * 60)
    print("🎉 Enhanced bot testing completed!")
    print("\n📋 Next steps:")
    print("   1. Run: streamlit run inventory_bot_enhanced.py")
    print("   2. Open: http://localhost:8501")
    print("   3. Test the enhanced web interface with tabs")
    
    return True

if __name__ == "__main__":
    test_enhanced_bot()
