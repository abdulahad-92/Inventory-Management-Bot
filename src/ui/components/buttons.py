"""
Reusable Button Components

This module provides various button components for the enhanced UI.
"""

import streamlit as st
from typing import Optional, Dict, Any, Callable

def create_button(text: str, button_type: str = "primary", size: str = "md", 
                 icon: Optional[str] = None, disabled: bool = False,
                 full_width: bool = False, onclick: Optional[str] = None) -> str:
    """
    Create a modern button component.
    
    Args:
        text: Button text
        button_type: Button type (primary, secondary, success, warning, error, ghost)
        size: Button size (sm, md, lg)
        icon: Optional icon
        disabled: Whether button is disabled
        full_width: Whether button takes full width
        onclick: Optional onclick handler
    
    Returns:
        HTML string for the button
    """
    disabled_class = "disabled" if disabled else ""
    full_width_class = "btn--full" if full_width else ""
    icon_html = f'<span class="btn__icon">{icon}</span>' if icon else ""
    
    onclick_attr = f'onclick="{onclick}"' if onclick else ""
    
    return f"""
    <button class="btn btn--{button_type} btn--{size} {full_width_class} {disabled_class}" 
            {onclick_attr} {'disabled' if disabled else ''}>
        {icon_html}
        <span class="btn__text">{text}</span>
    </button>
    """

def create_button_group(buttons: list, orientation: str = "horizontal") -> str:
    """
    Create a group of buttons.
    
    Args:
        buttons: List of button dictionaries
        orientation: Button group orientation (horizontal, vertical)
    
    Returns:
        HTML string for the button group
    """
    orientation_class = f"btn-group--{orientation}"
    
    buttons_html = ""
    for button in buttons:
        buttons_html += create_button(
            text=button.get("text", ""),
            button_type=button.get("type", "primary"),
            size=button.get("size", "md"),
            icon=button.get("icon"),
            disabled=button.get("disabled", False),
            onclick=button.get("onclick")
        )
    
    return f"""
    <div class="btn-group {orientation_class}">
        {buttons_html}
    </div>
    """

def create_icon_button(icon: str, tooltip: str = "", button_type: str = "ghost",
                      size: str = "md", onclick: Optional[str] = None) -> str:
    """
    Create an icon-only button.
    
    Args:
        icon: Icon to display
        tooltip: Tooltip text
        button_type: Button type
        size: Button size
        onclick: Optional onclick handler
    
    Returns:
        HTML string for the icon button
    """
    tooltip_attr = f'title="{tooltip}"' if tooltip else ""
    onclick_attr = f'onclick="{onclick}"' if onclick else ""
    
    return f"""
    <button class="btn btn--{button_type} btn--{size} btn--icon" 
            {tooltip_attr} {onclick_attr}>
        <span class="btn__icon">{icon}</span>
    </button>
    """

def create_toggle_button(text: str, active: bool = False, button_type: str = "primary",
                        size: str = "md", icon: Optional[str] = None) -> str:
    """
    Create a toggle button component.
    
    Args:
        text: Button text
        active: Whether button is active
        button_type: Button type
        size: Button size
        icon: Optional icon
    
    Returns:
        HTML string for the toggle button
    """
    active_class = "btn--active" if active else ""
    icon_html = f'<span class="btn__icon">{icon}</span>' if icon else ""
    
    return f"""
    <button class="btn btn--{button_type} btn--{size} btn--toggle {active_class}">
        {icon_html}
        <span class="btn__text">{text}</span>
    </button>
    """

def create_action_buttons(actions: list) -> str:
    """
    Create a set of action buttons.
    
    Args:
        actions: List of action dictionaries
    
    Returns:
        HTML string for the action buttons
    """
    buttons_html = ""
    for action in actions:
        if action.get("type") == "icon":
            buttons_html += create_icon_button(
                icon=action.get("icon", ""),
                tooltip=action.get("tooltip", ""),
                button_type=action.get("button_type", "ghost"),
                size=action.get("size", "md"),
                onclick=action.get("onclick")
            )
        else:
            buttons_html += create_button(
                text=action.get("text", ""),
                button_type=action.get("button_type", "primary"),
                size=action.get("size", "md"),
                icon=action.get("icon"),
                disabled=action.get("disabled", False),
                onclick=action.get("onclick")
            )
    
    return f"""
    <div class="action-buttons">
        {buttons_html}
    </div>
    """

def create_floating_action_button(icon: str, onclick: str, 
                                 button_type: str = "primary") -> str:
    """
    Create a floating action button.
    
    Args:
        icon: Icon to display
        onclick: Onclick handler
        button_type: Button type
    
    Returns:
        HTML string for the floating action button
    """
    return f"""
    <button class="fab fab--{button_type}" onclick="{onclick}">
        <span class="fab__icon">{icon}</span>
    </button>
    """

def render_button(text: str, button_type: str = "primary", size: str = "md", 
                 icon: Optional[str] = None, disabled: bool = False,
                 full_width: bool = False, key: Optional[str] = None) -> bool:
    """
    Render a button using Streamlit.
    
    Args:
        text: Button text
        button_type: Button type
        size: Button size
        icon: Optional icon
        disabled: Whether button is disabled
        full_width: Whether button takes full width
        key: Unique key for the button
    
    Returns:
        True if button was clicked
    """
    if icon:
        text = f"{icon} {text}"
    
    return st.button(
        text,
        disabled=disabled,
        use_container_width=full_width,
        key=key
    )

def render_button_group(buttons: list, orientation: str = "horizontal"):
    """Render a button group using Streamlit."""
    group_html = create_button_group(buttons, orientation)
    st.markdown(group_html, unsafe_allow_html=True)

def render_action_buttons(actions: list):
    """Render action buttons using Streamlit."""
    buttons_html = create_action_buttons(actions)
    st.markdown(buttons_html, unsafe_allow_html=True)

def render_floating_action_button(icon: str, onclick: str, 
                                 button_type: str = "primary"):
    """Render a floating action button using Streamlit."""
    fab_html = create_floating_action_button(icon, onclick, button_type)
    st.markdown(fab_html, unsafe_allow_html=True)

# CSS for additional button styles
def load_button_styles():
    """Load additional button styles."""
    st.markdown("""
    <style>
        /* Button Group Styles */
        .btn-group {
            display: flex;
            gap: var(--space-2);
        }
        
        .btn-group--horizontal {
            flex-direction: row;
        }
        
        .btn-group--vertical {
            flex-direction: column;
        }
        
        /* Icon Button Styles */
        .btn--icon {
            width: 40px;
            height: 40px;
            padding: 0;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .btn--icon .btn__icon {
            margin: 0;
        }
        
        /* Toggle Button Styles */
        .btn--toggle {
            position: relative;
        }
        
        .btn--toggle.btn--active {
            background: var(--primary-600);
            color: white;
        }
        
        .btn--toggle.btn--active::after {
            content: '';
            position: absolute;
            bottom: -2px;
            left: 50%;
            transform: translateX(-50%);
            width: 20px;
            height: 2px;
            background: var(--primary-600);
            border-radius: 1px;
        }
        
        /* Action Buttons */
        .action-buttons {
            display: flex;
            gap: var(--space-2);
            align-items: center;
        }
        
        /* Floating Action Button */
        .fab {
            position: fixed;
            bottom: 24px;
            right: 24px;
            width: 56px;
            height: 56px;
            border-radius: 50%;
            border: none;
            box-shadow: var(--shadow-lg);
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            transition: all var(--transition-normal);
            z-index: 1000;
        }
        
        .fab:hover {
            transform: scale(1.1);
            box-shadow: var(--shadow-xl);
        }
        
        .fab--primary {
            background: var(--primary-500);
            color: white;
        }
        
        .fab--primary:hover {
            background: var(--primary-600);
        }
        
        .fab__icon {
            font-size: 24px;
        }
        
        /* Full Width Button */
        .btn--full {
            width: 100%;
        }
        
        /* Button States */
        .btn:active {
            transform: translateY(1px);
        }
        
        .btn:focus {
            outline: none;
            box-shadow: 0 0 0 3px var(--primary-100);
        }
        
        /* Responsive Buttons */
        @media (max-width: 768px) {
            .btn-group {
                flex-direction: column;
            }
            
            .btn-group .btn {
                width: 100%;
            }
            
            .fab {
                bottom: 16px;
                right: 16px;
                width: 48px;
                height: 48px;
            }
            
            .fab__icon {
                font-size: 20px;
            }
        }
    </style>
    """, unsafe_allow_html=True)
