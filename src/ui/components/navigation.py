"""
Enhanced Navigation Components

This module provides modern navigation components for the enhanced UI.
"""

import streamlit as st
from typing import Optional, Dict, Any, List

def create_sidebar_header(app_name: str = "Inventory Bot", 
                         app_icon: str = "📊", 
                         subtitle: str = "Enhanced Analytics") -> str:
    """
    Create a modern sidebar header.
    
    Args:
        app_name: Application name
        app_icon: Application icon
        subtitle: Application subtitle
    
    Returns:
        HTML string for the sidebar header
    """
    return f"""
    <div class="sidebar-header">
        <div class="sidebar-header__icon">{app_icon}</div>
        <div class="sidebar-header__content">
            <h2 class="sidebar-header__title">{app_name}</h2>
            <p class="sidebar-header__subtitle">{subtitle}</p>
        </div>
    </div>
    """

def create_nav_item(icon: str, label: str, key: str, active: bool = False,
                   badge: Optional[str] = None, disabled: bool = False) -> str:
    """
    Create a navigation item.
    
    Args:
        icon: Item icon
        label: Item label
        key: Item key
        active: Whether item is active
        badge: Optional badge text
        disabled: Whether item is disabled
    
    Returns:
        HTML string for the nav item
    """
    active_class = "nav-item--active" if active else ""
    disabled_class = "nav-item--disabled" if disabled else ""
    badge_html = f'<span class="nav-item__badge">{badge}</span>' if badge else ""
    
    return f"""
    <div class="nav-item {active_class} {disabled_class}" data-key="{key}">
        <div class="nav-item__icon">{icon}</div>
        <div class="nav-item__content">
            <span class="nav-item__label">{label}</span>
            {badge_html}
        </div>
        <div class="nav-item__arrow">›</div>
    </div>
    """

def create_nav_section(title: str, items: List[Dict], collapsible: bool = True) -> str:
    """
    Create a navigation section.
    
    Args:
        title: Section title
        items: List of navigation items
        collapsible: Whether section is collapsible
    
    Returns:
        HTML string for the nav section
    """
    collapsible_class = "nav-section--collapsible" if collapsible else ""
    
    items_html = ""
    for item in items:
        items_html += create_nav_item(
            icon=item.get("icon", ""),
            label=item.get("label", ""),
            key=item.get("key", ""),
            active=item.get("active", False),
            badge=item.get("badge"),
            disabled=item.get("disabled", False)
        )
    
    return f"""
    <div class="nav-section {collapsible_class}">
        <div class="nav-section__header">
            <h3 class="nav-section__title">{title}</h3>
            {f'<div class="nav-section__toggle">▼</div>' if collapsible else ''}
        </div>
        <div class="nav-section__items">
            {items_html}
        </div>
    </div>
    """

def create_modern_sidebar(nav_sections: List[Dict], 
                         app_name: str = "Inventory Bot",
                         app_icon: str = "📊",
                         subtitle: str = "Enhanced Analytics") -> str:
    """
    Create a complete modern sidebar.
    
    Args:
        nav_sections: List of navigation sections
        app_name: Application name
        app_icon: Application icon
        subtitle: Application subtitle
    
    Returns:
        HTML string for the complete sidebar
    """
    header_html = create_sidebar_header(app_name, app_icon, subtitle)
    
    sections_html = ""
    for section in nav_sections:
        sections_html += create_nav_section(
            title=section.get("title", ""),
            items=section.get("items", []),
            collapsible=section.get("collapsible", True)
        )
    
    return f"""
    <div class="modern-sidebar">
        {header_html}
        <div class="sidebar-content">
            {sections_html}
        </div>
        <div class="sidebar-footer">
            <div class="user-profile">
                <div class="user-avatar">👤</div>
                <div class="user-info">
                    <div class="user-name">Admin User</div>
                    <div class="user-role">Administrator</div>
                </div>
            </div>
        </div>
    </div>
    """

def create_modern_header(title: str, actions: Optional[List[Dict]] = None,
                        search_enabled: bool = True, notifications: bool = True) -> str:
    """
    Create a modern header.
    
    Args:
        title: Header title
        actions: List of action buttons
        search_enabled: Whether search is enabled
        notifications: Whether notifications are enabled
    
    Returns:
        HTML string for the header
    """
    search_html = ""
    if search_enabled:
        search_html = """
        <div class="header-search">
            <input type="text" placeholder="Search..." class="search-input">
            <button class="search-button">🔍</button>
        </div>
        """
    
    notifications_html = ""
    if notifications:
        notifications_html = """
        <div class="header-notifications">
            <button class="notification-button">🔔</button>
            <span class="notification-badge">3</span>
        </div>
        """
    
    actions_html = ""
    if actions:
        actions_html = '<div class="header-actions">'
        for action in actions:
            actions_html += f'<button class="btn btn--{action.get("type", "primary")} btn--sm">{action["label"]}</button>'
        actions_html += '</div>'
    
    return f"""
    <div class="modern-header">
        <div class="header-left">
            <h1 class="header-title">{title}</h1>
            {search_html}
        </div>
        <div class="header-right">
            {notifications_html}
            {actions_html}
        </div>
    </div>
    """

def create_breadcrumb(items: List[Dict]) -> str:
    """
    Create a breadcrumb navigation.
    
    Args:
        items: List of breadcrumb items
    
    Returns:
        HTML string for the breadcrumb
    """
    breadcrumb_html = ""
    for i, item in enumerate(items):
        is_last = i == len(items) - 1
        active_class = "breadcrumb-item--active" if is_last else ""
        
        if is_last:
            breadcrumb_html += f'<span class="breadcrumb-item {active_class}">{item["label"]}</span>'
        else:
            breadcrumb_html += f'<a href="#" class="breadcrumb-item {active_class}">{item["label"]}</a>'
        
        if not is_last:
            breadcrumb_html += '<span class="breadcrumb-separator">›</span>'
    
    return f"""
    <nav class="breadcrumb">
        {breadcrumb_html}
    </nav>
    """

def create_tab_navigation(tabs: List[Dict], active_tab: str = "") -> str:
    """
    Create a modern tab navigation.
    
    Args:
        tabs: List of tab dictionaries
        active_tab: Currently active tab key
    
    Returns:
        HTML string for the tab navigation
    """
    tabs_html = ""
    for tab in tabs:
        is_active = tab.get("key") == active_tab
        active_class = "tab-item--active" if is_active else ""
        badge_html = f'<span class="tab-badge">{tab.get("badge")}</span>' if tab.get("badge") else ""
        
        tabs_html += f"""
        <div class="tab-item {active_class}" data-key="{tab.get('key', '')}">
            <div class="tab-icon">{tab.get('icon', '')}</div>
            <div class="tab-content">
                <span class="tab-label">{tab.get('label', '')}</span>
                {badge_html}
            </div>
        </div>
        """
    
    return f"""
    <div class="tab-navigation">
        {tabs_html}
    </div>
    """

def render_modern_sidebar(nav_sections: List[Dict], 
                         app_name: str = "Inventory Bot",
                         app_icon: str = "📊",
                         subtitle: str = "Enhanced Analytics"):
    """Render a modern sidebar using Streamlit."""
    sidebar_html = create_modern_sidebar(nav_sections, app_name, app_icon, subtitle)
    st.markdown(sidebar_html, unsafe_allow_html=True)

def render_modern_header(title: str, actions: Optional[List[Dict]] = None,
                        search_enabled: bool = True, notifications: bool = True):
    """Render a modern header using Streamlit."""
    header_html = create_modern_header(title, actions, search_enabled, notifications)
    st.markdown(header_html, unsafe_allow_html=True)

def render_breadcrumb(items: List[Dict]):
    """Render breadcrumb navigation using Streamlit."""
    breadcrumb_html = create_breadcrumb(items)
    st.markdown(breadcrumb_html, unsafe_allow_html=True)

def render_tab_navigation(tabs: List[Dict], active_tab: str = ""):
    """Render tab navigation using Streamlit."""
    tab_html = create_tab_navigation(tabs, active_tab)
    st.markdown(tab_html, unsafe_allow_html=True)

# CSS for navigation components
def load_navigation_styles():
    """Load navigation component styles."""
    st.markdown("""
    <style>
        /* Sidebar Styles */
        .modern-sidebar {
            background: white;
            border-right: 1px solid var(--neutral-200);
            height: 100vh;
            display: flex;
            flex-direction: column;
        }
        
        .sidebar-header {
            padding: var(--space-6);
            border-bottom: 1px solid var(--neutral-200);
            display: flex;
            align-items: center;
            gap: var(--space-3);
        }
        
        .sidebar-header__icon {
            font-size: var(--text-3xl);
            width: 48px;
            height: 48px;
            border-radius: var(--radius-lg);
            background: var(--primary-50);
            color: var(--primary-600);
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .sidebar-header__title {
            font-size: var(--text-xl);
            font-weight: var(--font-bold);
            margin: 0;
            color: var(--neutral-900);
        }
        
        .sidebar-header__subtitle {
            font-size: var(--text-sm);
            color: var(--neutral-600);
            margin: 0;
        }
        
        .sidebar-content {
            flex: 1;
            padding: var(--space-4);
            overflow-y: auto;
        }
        
        .sidebar-footer {
            padding: var(--space-4);
            border-top: 1px solid var(--neutral-200);
        }
        
        .user-profile {
            display: flex;
            align-items: center;
            gap: var(--space-3);
        }
        
        .user-avatar {
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background: var(--neutral-100);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: var(--text-lg);
        }
        
        .user-name {
            font-weight: var(--font-medium);
            color: var(--neutral-900);
        }
        
        .user-role {
            font-size: var(--text-sm);
            color: var(--neutral-600);
        }
        
        /* Navigation Section */
        .nav-section {
            margin-bottom: var(--space-6);
        }
        
        .nav-section__header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: var(--space-2);
        }
        
        .nav-section__title {
            font-size: var(--text-sm);
            font-weight: var(--font-semibold);
            color: var(--neutral-600);
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin: 0;
        }
        
        .nav-section__toggle {
            font-size: var(--text-sm);
            color: var(--neutral-500);
            cursor: pointer;
            transition: transform var(--transition-fast);
        }
        
        .nav-section--collapsible .nav-section__toggle:hover {
            transform: rotate(180deg);
        }
        
        .nav-section__items {
            display: flex;
            flex-direction: column;
            gap: var(--space-1);
        }
        
        /* Navigation Item */
        .nav-item {
            display: flex;
            align-items: center;
            padding: var(--space-3);
            border-radius: var(--radius-lg);
            cursor: pointer;
            transition: all var(--transition-fast);
            gap: var(--space-3);
        }
        
        .nav-item:hover {
            background: var(--neutral-50);
        }
        
        .nav-item--active {
            background: var(--primary-50);
            color: var(--primary-700);
        }
        
        .nav-item--disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        .nav-item__icon {
            font-size: var(--text-lg);
            width: 24px;
            text-align: center;
        }
        
        .nav-item__content {
            flex: 1;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        
        .nav-item__label {
            font-weight: var(--font-medium);
        }
        
        .nav-item__badge {
            background: var(--error-500);
            color: white;
            font-size: var(--text-xs);
            padding: 2px 6px;
            border-radius: var(--radius-full);
            font-weight: var(--font-medium);
        }
        
        .nav-item__arrow {
            font-size: var(--text-sm);
            color: var(--neutral-400);
        }
        
        /* Header Styles */
        .modern-header {
            background: white;
            border-bottom: 1px solid var(--neutral-200);
            padding: var(--space-4) var(--space-6);
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        
        .header-left {
            display: flex;
            align-items: center;
            gap: var(--space-6);
        }
        
        .header-title {
            font-size: var(--text-2xl);
            font-weight: var(--font-bold);
            margin: 0;
            color: var(--neutral-900);
        }
        
        .header-search {
            display: flex;
            align-items: center;
            background: var(--neutral-50);
            border-radius: var(--radius-lg);
            padding: var(--space-2) var(--space-3);
            border: 1px solid var(--neutral-200);
        }
        
        .search-input {
            border: none;
            background: transparent;
            outline: none;
            font-size: var(--text-sm);
            width: 200px;
        }
        
        .search-button {
            background: none;
            border: none;
            cursor: pointer;
            color: var(--neutral-500);
        }
        
        .header-right {
            display: flex;
            align-items: center;
            gap: var(--space-4);
        }
        
        .header-notifications {
            position: relative;
        }
        
        .notification-button {
            background: none;
            border: none;
            font-size: var(--text-lg);
            cursor: pointer;
            color: var(--neutral-600);
        }
        
        .notification-badge {
            position: absolute;
            top: -4px;
            right: -4px;
            background: var(--error-500);
            color: white;
            font-size: var(--text-xs);
            padding: 2px 6px;
            border-radius: var(--radius-full);
            font-weight: var(--font-medium);
        }
        
        .header-actions {
            display: flex;
            gap: var(--space-2);
        }
        
        /* Breadcrumb Styles */
        .breadcrumb {
            display: flex;
            align-items: center;
            gap: var(--space-2);
            padding: var(--space-4) var(--space-6);
            background: var(--neutral-50);
            border-bottom: 1px solid var(--neutral-200);
        }
        
        .breadcrumb-item {
            color: var(--neutral-600);
            text-decoration: none;
            font-size: var(--text-sm);
            transition: color var(--transition-fast);
        }
        
        .breadcrumb-item:hover {
            color: var(--primary-600);
        }
        
        .breadcrumb-item--active {
            color: var(--neutral-900);
            font-weight: var(--font-medium);
        }
        
        .breadcrumb-separator {
            color: var(--neutral-400);
            font-size: var(--text-sm);
        }
        
        /* Tab Navigation Styles */
        .tab-navigation {
            display: flex;
            background: white;
            border-bottom: 1px solid var(--neutral-200);
            overflow-x: auto;
        }
        
        .tab-item {
            display: flex;
            align-items: center;
            padding: var(--space-4) var(--space-6);
            cursor: pointer;
            transition: all var(--transition-fast);
            gap: var(--space-2);
            border-bottom: 2px solid transparent;
            white-space: nowrap;
        }
        
        .tab-item:hover {
            background: var(--neutral-50);
        }
        
        .tab-item--active {
            color: var(--primary-600);
            border-bottom-color: var(--primary-500);
            background: var(--primary-50);
        }
        
        .tab-icon {
            font-size: var(--text-lg);
        }
        
        .tab-content {
            display: flex;
            align-items: center;
            gap: var(--space-2);
        }
        
        .tab-label {
            font-weight: var(--font-medium);
        }
        
        .tab-badge {
            background: var(--error-500);
            color: white;
            font-size: var(--text-xs);
            padding: 2px 6px;
            border-radius: var(--radius-full);
            font-weight: var(--font-medium);
        }
        
        /* Responsive Design */
        @media (max-width: 768px) {
            .modern-sidebar {
                display: none;
            }
            
            .modern-header {
                padding: var(--space-3) var(--space-4);
            }
            
            .header-left {
                gap: var(--space-3);
            }
            
            .header-search {
                display: none;
            }
            
            .tab-navigation {
                padding: 0 var(--space-2);
            }
            
            .tab-item {
                padding: var(--space-3) var(--space-4);
            }
        }
    </style>
    """, unsafe_allow_html=True)
