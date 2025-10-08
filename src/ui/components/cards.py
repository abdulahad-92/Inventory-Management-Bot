"""
Reusable Card Components

This module provides various card components for the enhanced UI.
"""

import streamlit as st
from typing import Optional, Dict, Any

def create_metric_card(title: str, value: str, change: Optional[str] = None, 
                      icon: str = "📊", color: str = "primary", 
                      change_type: str = "neutral") -> str:
    """
    Create a modern metric card component.
    
    Args:
        title: Card title
        value: Main value to display
        change: Change indicator (e.g., "+12.5%")
        icon: Icon to display
        color: Color theme (primary, success, warning, error)
        change_type: Type of change (positive, negative, neutral)
    
    Returns:
        HTML string for the metric card
    """
    change_class = f"metric-card__change--{change_type}" if change_type != "neutral" else ""
    change_html = f'<div class="metric-card__change {change_class}">{change}</div>' if change else ""
    
    return f"""
    <div class="metric-card metric-card--{color}">
        <div class="metric-card__icon">{icon}</div>
        <div class="metric-card__content">
            <h3 class="metric-card__title">{title}</h3>
            <div class="metric-card__value">{value}</div>
            {change_html}
        </div>
    </div>
    """

def create_info_card(title: str, content: str, icon: Optional[str] = None,
                    color: str = "primary", actions: Optional[list] = None) -> str:
    """
    Create an information card component.
    
    Args:
        title: Card title
        content: Card content
        icon: Optional icon
        color: Color theme
        actions: List of action buttons
    
    Returns:
        HTML string for the info card
    """
    icon_html = f'<div class="info-card__icon">{icon}</div>' if icon else ""
    
    actions_html = ""
    if actions:
        actions_html = '<div class="info-card__actions">'
        for action in actions:
            actions_html += f'<button class="btn btn--{action.get("type", "primary")} btn--sm">{action["label"]}</button>'
        actions_html += '</div>'
    
    return f"""
    <div class="modern-card modern-card--{color}">
        {icon_html}
        <h3 class="info-card__title">{title}</h3>
        <div class="info-card__content">{content}</div>
        {actions_html}
    </div>
    """

def create_chart_card(title: str, chart_html: str, controls: Optional[list] = None) -> str:
    """
    Create a chart card component.
    
    Args:
        title: Card title
        chart_html: Chart HTML content
        controls: Optional control buttons
    
    Returns:
        HTML string for the chart card
    """
    controls_html = ""
    if controls:
        controls_html = '<div class="chart-card__controls">'
        for control in controls:
            controls_html += f'<button class="btn btn--{control.get("type", "secondary")} btn--sm">{control["label"]}</button>'
        controls_html += '</div>'
    
    return f"""
    <div class="modern-card chart-card">
        <div class="chart-card__header">
            <h3 class="chart-card__title">{title}</h3>
            {controls_html}
        </div>
        <div class="chart-card__content">
            {chart_html}
        </div>
    </div>
    """

def create_status_card(title: str, status: str, message: str, 
                      status_type: str = "info") -> str:
    """
    Create a status card component.
    
    Args:
        title: Card title
        status: Status text
        message: Status message
        status_type: Type of status (info, success, warning, error)
    
    Returns:
        HTML string for the status card
    """
    status_icons = {
        "info": "ℹ️",
        "success": "✅",
        "warning": "⚠️",
        "error": "❌"
    }
    
    icon = status_icons.get(status_type, "ℹ️")
    
    return f"""
    <div class="modern-card status-card status-card--{status_type}">
        <div class="status-card__header">
            <div class="status-card__icon">{icon}</div>
            <div class="status-card__content">
                <h3 class="status-card__title">{title}</h3>
                <div class="status-card__status">{status}</div>
            </div>
        </div>
        <div class="status-card__message">{message}</div>
    </div>
    """

def create_progress_card(title: str, progress: float, total: float, 
                        unit: str = "", color: str = "primary") -> str:
    """
    Create a progress card component.
    
    Args:
        title: Card title
        progress: Current progress value
        total: Total value
        unit: Unit of measurement
        color: Color theme
    
    Returns:
        HTML string for the progress card
    """
    percentage = (progress / total * 100) if total > 0 else 0
    
    return f"""
    <div class="modern-card progress-card">
        <h3 class="progress-card__title">{title}</h3>
        <div class="progress-card__content">
            <div class="progress-card__values">
                <span class="progress-card__current">{progress:,.0f}{unit}</span>
                <span class="progress-card__total">/ {total:,.0f}{unit}</span>
            </div>
            <div class="progress-card__bar">
                <div class="progress-card__fill progress-card__fill--{color}" 
                     style="width: {percentage:.1f}%"></div>
            </div>
            <div class="progress-card__percentage">{percentage:.1f}%</div>
        </div>
    </div>
    """

def create_metric_grid(metrics: list, columns: int = 4) -> str:
    """
    Create a grid of metric cards.
    
    Args:
        metrics: List of metric dictionaries
        columns: Number of columns
    
    Returns:
        HTML string for the metric grid
    """
    grid_class = f"dashboard-grid dashboard-grid--{columns}"
    
    cards_html = ""
    for metric in metrics:
        cards_html += create_metric_card(
            title=metric.get("title", ""),
            value=metric.get("value", ""),
            change=metric.get("change"),
            icon=metric.get("icon", "📊"),
            color=metric.get("color", "primary"),
            change_type=metric.get("change_type", "neutral")
        )
    
    return f"""
    <div class="{grid_class}">
        {cards_html}
    </div>
    """

def render_metric_card(title: str, value: str, change: Optional[str] = None, 
                      icon: str = "📊", color: str = "primary", 
                      change_type: str = "neutral"):
    """Render a metric card using Streamlit."""
    card_html = create_metric_card(title, value, change, icon, color, change_type)
    st.markdown(card_html, unsafe_allow_html=True)

def render_info_card(title: str, content: str, icon: Optional[str] = None,
                    color: str = "primary", actions: Optional[list] = None):
    """Render an info card using Streamlit."""
    card_html = create_info_card(title, content, icon, color, actions)
    st.markdown(card_html, unsafe_allow_html=True)

def render_chart_card(title: str, chart_html: str, controls: Optional[list] = None):
    """Render a chart card using Streamlit."""
    card_html = create_chart_card(title, chart_html, controls)
    st.markdown(card_html, unsafe_allow_html=True)

def render_status_card(title: str, status: str, message: str, 
                      status_type: str = "info"):
    """Render a status card using Streamlit."""
    card_html = create_status_card(title, status, message, status_type)
    st.markdown(card_html, unsafe_allow_html=True)

def render_progress_card(title: str, progress: float, total: float, 
                        unit: str = "", color: str = "primary"):
    """Render a progress card using Streamlit."""
    card_html = create_progress_card(title, progress, total, unit, color)
    st.markdown(card_html, unsafe_allow_html=True)

def render_metric_grid(metrics: list, columns: int = 4):
    """Render a metric grid using Streamlit."""
    grid_html = create_metric_grid(metrics, columns)
    st.markdown(grid_html, unsafe_allow_html=True)
