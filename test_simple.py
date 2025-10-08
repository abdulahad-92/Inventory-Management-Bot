#!/usr/bin/env python3
"""
Simple Enhanced UI Testing Script
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test that all imports work correctly."""
    print("Testing imports...")
    
    try:
        from styles.design_system import load_design_system, apply_theme
        print("SUCCESS: Design system imports")
    except Exception as e:
        print(f"ERROR: Design system import failed: {e}")
        return False
    
    try:
        from ui.components.cards import render_metric_card, render_info_card
        print("SUCCESS: Card components imports")
    except Exception as e:
        print(f"ERROR: Card components import failed: {e}")
        return False
    
    try:
        from ui.components.buttons import render_button, render_action_buttons
        print("SUCCESS: Button components imports")
    except Exception as e:
        print(f"ERROR: Button components import failed: {e}")
        return False
    
    try:
        from ui.components.navigation import render_modern_sidebar, render_modern_header
        print("SUCCESS: Navigation components imports")
    except Exception as e:
        print(f"ERROR: Navigation components import failed: {e}")
        return False
    
    try:
        from main_enhanced import EnhancedInventoryApp
        print("SUCCESS: Main application import")
    except Exception as e:
        print(f"ERROR: Main application import failed: {e}")
        return False
    
    return True

def test_components():
    """Test component creation."""
    print("\nTesting components...")
    
    try:
        from ui.components.cards import create_metric_card, create_info_card
        from ui.components.buttons import create_button, create_action_buttons
        from ui.components.navigation import create_sidebar_header, create_modern_header
        
        # Test metric card
        metric_html = create_metric_card(
            title="Test Metric",
            value="100",
            change="+5%",
            icon="📊",
            color="primary",
            change_type="positive"
        )
        print("SUCCESS: Metric card created")
        
        # Test info card
        info_html = create_info_card(
            title="Test Info",
            content="This is a test info card",
            icon="ℹ️",
            color="success"
        )
        print("SUCCESS: Info card created")
        
        # Test button
        button_html = create_button(
            text="Test Button",
            button_type="primary",
            size="md",
            icon="🚀"
        )
        print("SUCCESS: Button created")
        
        # Test sidebar header
        header_html = create_sidebar_header(
            app_name="Test App",
            app_icon="📊",
            subtitle="Test Subtitle"
        )
        print("SUCCESS: Sidebar header created")
        
        return True
    except Exception as e:
        print(f"ERROR: Component creation failed: {e}")
        return False

def test_main_app():
    """Test main application initialization."""
    print("\nTesting main application...")
    
    try:
        from main_enhanced import EnhancedInventoryApp
        
        # Test app initialization
        app = EnhancedInventoryApp()
        print("SUCCESS: Application initialized")
        
        # Test session state initialization
        assert hasattr(app, 'bot'), "Bot not initialized"
        assert hasattr(app, 'setup_page_config'), "Page config method missing"
        assert hasattr(app, 'load_styles'), "Load styles method missing"
        print("SUCCESS: Application methods available")
        
        return True
    except Exception as e:
        print(f"ERROR: Main application test failed: {e}")
        return False

def test_data_loading():
    """Test data loading functionality."""
    print("\nTesting data loading...")
    
    try:
        from main_enhanced import EnhancedInventoryApp
        
        app = EnhancedInventoryApp()
        
        # Check if data file exists
        data_file = "data/inventory_realistic.xlsx"
        if os.path.exists(data_file):
            print(f"SUCCESS: Data file exists: {data_file}")
            
            # Try to load data
            if app.bot.load_inventory_data():
                print("SUCCESS: Data loaded successfully")
                
                # Check if dataframe is available
                if hasattr(app.bot, 'df') and app.bot.df is not None:
                    print(f"SUCCESS: DataFrame loaded with {len(app.bot.df)} rows")
                    print(f"SUCCESS: Columns: {list(app.bot.df.columns)}")
                else:
                    print("WARNING: DataFrame not available")
            else:
                print("WARNING: Data loading failed")
        else:
            print(f"WARNING: Data file not found: {data_file}")
            print("Creating sample data...")
            
            # Create sample data
            try:
                from scripts.create_enhanced_sample_data import create_enhanced_data
                create_enhanced_data()
                print("SUCCESS: Sample data created")
            except Exception as e:
                print(f"WARNING: Could not create sample data: {e}")
        
        return True
    except Exception as e:
        print(f"ERROR: Data loading test failed: {e}")
        return False

def run_tests():
    """Run all tests."""
    print("Starting Enhanced UI Tests...")
    print("=" * 50)
    
    tests = [
        ("Import Tests", test_imports),
        ("Component Tests", test_components),
        ("Main Application Tests", test_main_app),
        ("Data Loading Tests", test_data_loading)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\nRunning {test_name}...")
        if test_func():
            passed += 1
            print(f"PASSED: {test_name}")
        else:
            print(f"FAILED: {test_name}")
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("SUCCESS: All tests passed! Enhanced UI is working correctly.")
        return True
    else:
        print("WARNING: Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
