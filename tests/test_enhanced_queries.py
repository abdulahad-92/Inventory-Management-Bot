"""
Test script for enhanced business intelligence queries
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from inventory_bot_enhanced import EnhancedInventoryBot

def test_enhanced_queries():
    """Test the enhanced business intelligence capabilities"""
    
    print("🧪 TESTING ENHANCED BUSINESS INTELLIGENCE QUERIES")
    print("=" * 60)
    
    # Initialize bot
    bot = EnhancedInventoryBot()
    
    # Load data
    print("📊 Loading inventory data...")
    if not bot.load_inventory_data("inventory_realistic.xlsx"):
        print("❌ Failed to load inventory data")
        return
    
    print("✅ Data loaded successfully")
    
    # Perform analysis
    print("\n🔍 Performing enhanced analysis...")
    analysis = bot.analyze_inventory()
    if analysis is None:
        print("❌ Analysis failed")
        return
    
    print("✅ Analysis completed")
    
    # Test business intelligence features
    print("\n💡 Testing Business Intelligence Features:")
    print("-" * 40)
    
    # Test profit optimization
    print("\n1. 💰 Profit Optimization Insights:")
    profit_insights = bot.get_profit_optimization_insights()
    if profit_insights:
        print("   ✅ Top Profit Generators:")
        if not profit_insights['top_profit_generators'].empty:
            for _, row in profit_insights['top_profit_generators'].head(3).iterrows():
                print(f"      - {row['Item_Name']}: ${row['Weekly_Profit']:.2f} weekly profit")
        else:
            print("      No profit data available")
        
        print("   ✅ Low Margin Opportunities:")
        if not profit_insights['low_margin_opportunities'].empty:
            for _, row in profit_insights['low_margin_opportunities'].head(3).iterrows():
                print(f"      - {row['Item_Name']}: {row['Profit_Margin']:.1f}% margin")
        else:
            print("      No low margin items found")
    
    # Test purchasing priorities
    print("\n2. 🛒 Purchasing Priorities:")
    priorities = bot.get_purchasing_priorities()
    if priorities:
        print("   ✅ High Priority Items:")
        if not priorities['high_priority'].empty:
            for _, row in priorities['high_priority'].head(3).iterrows():
                print(f"      - {row['Item_Name']}: {row['Quantity']} units, {row['Sales_Last_Week']} sales/week")
        else:
            print("      No high priority items identified")
        
        print("   ✅ Restock Needed:")
        if not priorities['restock_needed'].empty:
            for _, row in priorities['restock_needed'].head(3).iterrows():
                print(f"      - {row['Item_Name']}: {row['Quantity']}/{row['Min_Stock_Level']} units")
        else:
            print("      No immediate restock needed")
    
    # Test business summary
    print("\n3. 📊 Business Intelligence Summary:")
    summary = bot.get_business_intelligence_summary()
    if summary:
        print(summary)
    
    # Test specific queries
    print("\n4. 🤖 Testing Specific Queries:")
    print("-" * 30)
    
    # Setup AI components
    print("   Setting up AI components...")
    if bot.setup_vector_store():
        bot.setup_qa_chain()
        print("   ✅ AI components ready")
        
        # Test queries
        test_queries = [
            "What are my top-selling electronics?",
            "How can we earn more profits?",
            "What items should we purchase first priority?",
            "Which items have the highest profit margins?",
            "Show me items that need immediate restocking"
        ]
        
        for query in test_queries:
            print(f"\n   🔍 Query: {query}")
            try:
                response = bot.query_inventory(query)
                print(f"   🤖 Response: {response[:200]}...")
            except Exception as e:
                print(f"   ❌ Error: {str(e)}")
    else:
        print("   ❌ Failed to setup AI components")
    
    print("\n🎉 Enhanced Business Intelligence Testing Complete!")
    print("=" * 60)

if __name__ == "__main__":
    test_enhanced_queries()
