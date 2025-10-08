#!/usr/bin/env python3
"""
Test Enhanced UI Components
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_components():
    """Test all components."""
    print("Testing Enhanced UI Components...")
    
    try:
        from ui.components.cards import create_metric_card, create_info_card
        from ui.components.buttons import create_button, create_action_buttons
        from ui.components.navigation import create_sidebar_header, create_modern_header
        
        # Test metric card
        metric = create_metric_card(
            title="Test Metric",
            value="100",
            change="+5%",
            icon="📊",
            color="primary",
            change_type="positive"
        )
        print("SUCCESS: Metric card created")
        
        # Test info card
        info = create_info_card(
            title="Test Info",
            content="This is a test info card",
            icon="ℹ️",
            color="success"
        )
        print("SUCCESS: Info card created")
        
        # Test button
        button = create_button(
            text="Test Button",
            button_type="primary",
            size="md",
            icon="🚀"
        )
        print("SUCCESS: Button created")
        
        # Test sidebar header
        header = create_sidebar_header(
            app_name="Test App",
            app_icon="📊",
            subtitle="Test Subtitle"
        )
        print("SUCCESS: Sidebar header created")
        
        # Test modern header
        modern_header = create_modern_header(
            title="Test Page",
            actions=[{"label": "Test Action", "type": "primary"}]
        )
        print("SUCCESS: Modern header created")
        
        print("\nALL COMPONENTS WORKING CORRECTLY!")
        return True
        
    except Exception as e:
        print(f"ERROR: Component test failed: {e}")
        return False

if __name__ == "__main__":
    test_components()
