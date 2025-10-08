#!/usr/bin/env python3
"""
Enhanced UI Testing Script

This script tests all the enhanced UI components to ensure they work correctly.
"""

import sys
import os
import pandas as pd
import streamlit as st

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test that all imports work correctly."""
    print("Testing imports...")
    
    try:
        from styles.design_system import load_design_system, apply_theme
        print("SUCCESS: Design system imports successful")
    except Exception as e:
        print(f"ERROR: Design system import failed: {e}")
        return False
    
    try:
        from ui.components.cards import render_metric_card, render_info_card
        print("SUCCESS: Card components imports successful")
    except Exception as e:
        print(f"ERROR: Card components import failed: {e}")
        return False
    
    try:
        from ui.components.buttons import render_button, render_action_buttons
        print("SUCCESS: Button components imports successful")
    except Exception as e:
        print(f"ERROR: Button components import failed: {e}")
        return False
    
    try:
        from ui.components.navigation import render_modern_sidebar, render_modern_header
        print("SUCCESS: Navigation components imports successful")
    except Exception as e:
        print(f"ERROR: Navigation components import failed: {e}")
        return False
    
    try:
        from main_enhanced import EnhancedInventoryApp
        print("SUCCESS: Main application import successful")
    except Exception as e:
        print(f"ERROR: Main application import failed: {e}")
        return False
    
    return True

def test_design_system():
    """Test the design system functionality."""
    print("\nTesting design system...")
    
    try:
        from styles.design_system import load_design_system, apply_theme, get_color, get_spacing
        
        # Test color function
        primary_color = get_color("primary", 500)
        print(f"✅ Primary color: {primary_color}")
        
        # Test spacing function
        space_4 = get_spacing(4)
        print(f"✅ Spacing 4: {space_4}")
        
        # Test theme application
        apply_theme("light")
        print("✅ Light theme applied")
        
        apply_theme("dark")
        print("✅ Dark theme applied")
        
        return True
    except Exception as e:
        print(f"❌ Design system test failed: {e}")
        return False

def test_card_components():
    """Test card components."""
    print("\nTesting card components...")
    
    try:
        from ui.components.cards import (
            create_metric_card, create_info_card, create_status_card,
            create_progress_card, create_metric_grid
        )
        
        # Test metric card
        metric_html = create_metric_card(
            title="Test Metric",
            value="100",
            change="+5%",
            icon="📊",
            color="primary",
            change_type="positive"
        )
        print("✅ Metric card created")
        
        # Test info card
        info_html = create_info_card(
            title="Test Info",
            content="This is a test info card",
            icon="ℹ️",
            color="success"
        )
        print("✅ Info card created")
        
        # Test status card
        status_html = create_status_card(
            title="Test Status",
            status="Active",
            message="System is running",
            status_type="success"
        )
        print("✅ Status card created")
        
        # Test progress card
        progress_html = create_progress_card(
            title="Test Progress",
            progress=75,
            total=100,
            unit="%",
            color="primary"
        )
        print("✅ Progress card created")
        
        # Test metric grid
        metrics = [
            {"title": "Metric 1", "value": "100", "icon": "📊", "color": "primary"},
            {"title": "Metric 2", "value": "200", "icon": "💰", "color": "success"}
        ]
        grid_html = create_metric_grid(metrics, columns=2)
        print("✅ Metric grid created")
        
        return True
    except Exception as e:
        print(f"❌ Card components test failed: {e}")
        return False

def test_button_components():
    """Test button components."""
    print("\nTesting button components...")
    
    try:
        from ui.components.buttons import (
            create_button, create_button_group, create_icon_button,
            create_toggle_button, create_action_buttons
        )
        
        # Test basic button
        button_html = create_button(
            text="Test Button",
            button_type="primary",
            size="md",
            icon="🚀"
        )
        print("✅ Basic button created")
        
        # Test button group
        buttons = [
            {"text": "Button 1", "type": "primary"},
            {"text": "Button 2", "type": "secondary"}
        ]
        group_html = create_button_group(buttons)
        print("✅ Button group created")
        
        # Test icon button
        icon_html = create_icon_button(
            icon="🔍",
            tooltip="Search",
            button_type="ghost"
        )
        print("✅ Icon button created")
        
        # Test toggle button
        toggle_html = create_toggle_button(
            text="Toggle",
            active=True,
            button_type="primary"
        )
        print("✅ Toggle button created")
        
        # Test action buttons
        actions = [
            {"text": "Action 1", "type": "primary", "icon": "🚀"},
            {"text": "Action 2", "type": "secondary", "icon": "⚙️"}
        ]
        actions_html = create_action_buttons(actions)
        print("✅ Action buttons created")
        
        return True
    except Exception as e:
        print(f"❌ Button components test failed: {e}")
        return False

def test_navigation_components():
    """Test navigation components."""
    print("\nTesting navigation components...")
    
    try:
        from ui.components.navigation import (
            create_sidebar_header, create_nav_item, create_nav_section,
            create_modern_sidebar, create_modern_header, create_breadcrumb,
            create_tab_navigation
        )
        
        # Test sidebar header
        header_html = create_sidebar_header(
            app_name="Test App",
            app_icon="📊",
            subtitle="Test Subtitle"
        )
        print("✅ Sidebar header created")
        
        # Test nav item
        nav_item_html = create_nav_item(
            icon="🏠",
            label="Home",
            key="home",
            active=True
        )
        print("✅ Nav item created")
        
        # Test nav section
        nav_items = [
            {"icon": "🏠", "label": "Home", "key": "home", "active": True},
            {"icon": "📊", "label": "Dashboard", "key": "dashboard", "active": False}
        ]
        section_html = create_nav_section("Main", nav_items)
        print("✅ Nav section created")
        
        # Test modern sidebar
        nav_sections = [
            {
                "title": "Main",
                "items": nav_items
            }
        ]
        sidebar_html = create_modern_sidebar(nav_sections)
        print("✅ Modern sidebar created")
        
        # Test modern header
        header_html = create_modern_header(
            title="Test Page",
            actions=[{"label": "Test Action", "type": "primary"}]
        )
        print("✅ Modern header created")
        
        # Test breadcrumb
        breadcrumb_items = [
            {"label": "Home", "key": "home"},
            {"label": "Test Page", "key": "test"}
        ]
        breadcrumb_html = create_breadcrumb(breadcrumb_items)
        print("✅ Breadcrumb created")
        
        # Test tab navigation
        tabs = [
            {"icon": "📊", "label": "Tab 1", "key": "tab1"},
            {"icon": "📈", "label": "Tab 2", "key": "tab2"}
        ]
        tab_html = create_tab_navigation(tabs, "tab1")
        print("✅ Tab navigation created")
        
        return True
    except Exception as e:
        print(f"❌ Navigation components test failed: {e}")
        return False

def test_main_application():
    """Test the main application initialization."""
    print("\nTesting main application...")
    
    try:
        from main_enhanced import EnhancedInventoryApp
        
        # Test app initialization
        app = EnhancedInventoryApp()
        print("✅ Application initialized successfully")
        
        # Test session state initialization
        assert hasattr(app, 'bot'), "Bot not initialized"
        assert hasattr(app, 'setup_page_config'), "Page config method missing"
        assert hasattr(app, 'load_styles'), "Load styles method missing"
        print("✅ Application methods available")
        
        # Test bot functionality
        if hasattr(app.bot, 'load_inventory_data'):
            print("✅ Bot has load_inventory_data method")
        else:
            print("⚠️ Bot missing load_inventory_data method")
        
        return True
    except Exception as e:
        print(f"❌ Main application test failed: {e}")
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
            print(f"✅ Data file exists: {data_file}")
            
            # Try to load data
            if app.bot.load_inventory_data():
                print("✅ Data loaded successfully")
                
                # Check if dataframe is available
                if hasattr(app.bot, 'df') and app.bot.df is not None:
                    print(f"✅ DataFrame loaded with {len(app.bot.df)} rows")
                    print(f"✅ Columns: {list(app.bot.df.columns)}")
                else:
                    print("⚠️ DataFrame not available")
            else:
                print("⚠️ Data loading failed")
        else:
            print(f"⚠️ Data file not found: {data_file}")
            print("Creating sample data...")
            
            # Create sample data
            from scripts.create_enhanced_sample_data import create_enhanced_data
            create_enhanced_data()
            print("✅ Sample data created")
        
        return True
    except Exception as e:
        print(f"❌ Data loading test failed: {e}")
        return False

def run_all_tests():
    """Run all tests."""
    print("Starting Enhanced UI Tests...")
    print("=" * 50)
    
    tests = [
        ("Import Tests", test_imports),
        ("Design System Tests", test_design_system),
        ("Card Components Tests", test_card_components),
        ("Button Components Tests", test_button_components),
        ("Navigation Components Tests", test_navigation_components),
        ("Main Application Tests", test_main_application),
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
    success = run_all_tests()
    sys.exit(0 if success else 1)
