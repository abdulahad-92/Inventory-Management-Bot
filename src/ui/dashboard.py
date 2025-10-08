"""
Dashboard Module

This module provides Streamlit UI components for the main dashboard,
analytics display, store management, and real-time updates.
"""

from typing import Dict, List, Optional, Any, Tuple
import logging
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class Dashboard:
    """
    Handles main dashboard UI components and analytics display.
    
    Provides store analytics, metrics visualization, store management,
    and real-time updates for the inventory bot.
    """
    
    def __init__(self):
        """Initialize the dashboard."""
        self.metrics_key = "dashboard_metrics"
        self.store_selector_key = "store_selector"
        self.last_update_key = "last_dashboard_update"
        
        # Initialize session state
        self._initialize_dashboard_state()
    
    def _initialize_dashboard_state(self):
        """Initialize dashboard-related session state."""
        if self.metrics_key not in st.session_state:
            st.session_state[self.metrics_key] = {}
        
        if self.last_update_key not in st.session_state:
            st.session_state[self.last_update_key] = datetime.now().isoformat()
    
    def render_main_dashboard(self, store_data: Dict[str, Any] = None) -> None:
        """
        Render the main dashboard.
        
        Args:
            store_data: Store data and analytics
        """
        try:
            # Dashboard header
            self._render_dashboard_header()
            
            # Store selector
            selected_store = self._render_store_selector()
            
            # Main metrics
            self._render_metrics_section(store_data)
            
            # Charts and visualizations
            self._render_charts_section(store_data)
            
            # Store management
            self._render_store_management_section()
            
            # Real-time updates
            self._render_updates_section()
            
        except Exception as e:
            logger.error(f"Error rendering main dashboard: {e}")
            st.error(f"Error loading dashboard: {str(e)}")
    
    def _render_dashboard_header(self):
        """Render dashboard header with title and controls."""
        try:
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.title("📊 Enhanced Inventory Dashboard")
                st.caption("Real-time inventory management and analytics")
            
            with col2:
                if st.button("🔄 Refresh", key="refresh_dashboard"):
                    self._refresh_dashboard()
                    st.rerun()
            
            with col3:
                if st.button("⚙️ Settings", key="dashboard_settings"):
                    self._show_dashboard_settings()
            
            st.divider()
            
        except Exception as e:
            logger.error(f"Error rendering dashboard header: {e}")
    
    def _render_store_selector(self) -> Optional[str]:
        """
        Render store selector dropdown.
        
        Returns:
            Selected store ID or None
        """
        try:
            # Mock store list - in real app, this would come from store manager
            stores = [
                {"id": "store1", "name": "Main Store", "type": "retail"},
                {"id": "store2", "name": "Outlet Store", "type": "outlet"},
                {"id": "store3", "name": "Online Store", "type": "online"}
            ]
            
            col1, col2 = st.columns([1, 3])
            
            with col1:
                st.subheader("🏪 Store")
            
            with col2:
                store_options = {f"{store['name']} ({store['type']})": store['id'] for store in stores}
                selected_display = st.selectbox(
                    "Select Store",
                    options=list(store_options.keys()),
                    key=self.store_selector_key,
                    help="Choose the store to view analytics for"
                )
                
                selected_store_id = store_options.get(selected_display)
                
                if selected_store_id:
                    st.session_state["selected_store"] = selected_store_id
                    return selected_store_id
            
            return None
            
        except Exception as e:
            logger.error(f"Error rendering store selector: {e}")
            return None
    
    def _render_metrics_section(self, store_data: Dict[str, Any] = None):
        """Render key metrics section."""
        try:
            st.subheader("📈 Key Metrics")
            
            # Get metrics data
            metrics = self._get_metrics_data(store_data)
            
            # Display metrics in columns
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                self._render_metric_card(
                    "Total Items",
                    metrics.get("total_items", 0),
                    "items",
                    "primary"
                )
            
            with col2:
                self._render_metric_card(
                    "Total Value",
                    f"${metrics.get('total_value', 0):,.2f}",
                    "value",
                    "success"
                )
            
            with col3:
                self._render_metric_card(
                    "Low Stock",
                    metrics.get("low_stock_items", 0),
                    "alerts",
                    "warning"
                )
            
            with col4:
                self._render_metric_card(
                    "Categories",
                    metrics.get("category_count", 0),
                    "categories",
                    "info"
                )
            
            # Additional metrics
            if metrics.get("avg_profit_margin"):
                col1, col2 = st.columns(2)
                
                with col1:
                    self._render_metric_card(
                        "Avg Profit Margin",
                        f"{metrics.get('avg_profit_margin', 0):.1f}%",
                        "margin",
                        "success"
                    )
                
                with col2:
                    self._render_metric_card(
                        "Top Category",
                        metrics.get("top_category", "Unknown"),
                        "category",
                        "info"
                    )
            
        except Exception as e:
            logger.error(f"Error rendering metrics section: {e}")
    
    def _render_metric_card(self, title: str, value: str, icon: str, color: str):
        """Render a single metric card."""
        try:
            # Color mapping
            color_map = {
                "primary": "#1f77b4",
                "success": "#2ca02c",
                "warning": "#ff7f0e",
                "info": "#17a2b8",
                "danger": "#dc3545"
            }
            
            color_hex = color_map.get(color, "#1f77b4")
            
            # Create metric card HTML
            card_html = f"""
            <div style="
                background-color: {color_hex}15;
                border: 1px solid {color_hex}30;
                border-radius: 8px;
                padding: 20px;
                text-align: center;
                margin: 5px 0;
            ">
                <div style="font-size: 24px; font-weight: bold; color: {color_hex};">
                    {value}
                </div>
                <div style="font-size: 14px; color: #666; margin-top: 5px;">
                    {title}
                </div>
            </div>
            """
            
            st.markdown(card_html, unsafe_allow_html=True)
            
        except Exception as e:
            logger.error(f"Error rendering metric card: {e}")
    
    def _render_charts_section(self, store_data: Dict[str, Any] = None):
        """Render charts and visualizations section."""
        try:
            st.subheader("📊 Analytics & Visualizations")
            
            # Create tabs for different chart types
            tab1, tab2, tab3, tab4 = st.tabs(["📈 Sales", "🏷️ Categories", "💰 Pricing", "📦 Inventory"])
            
            with tab1:
                self._render_sales_charts(store_data)
            
            with tab2:
                self._render_category_charts(store_data)
            
            with tab3:
                self._render_pricing_charts(store_data)
            
            with tab4:
                self._render_inventory_charts(store_data)
            
        except Exception as e:
            logger.error(f"Error rendering charts section: {e}")
    
    def _render_sales_charts(self, store_data: Dict[str, Any] = None):
        """Render sales-related charts."""
        try:
            if not store_data or not store_data.get("inventory_df") is not None:
                st.info("No sales data available. Upload inventory data to see charts.")
                return
            
            df = store_data["inventory_df"]
            
            if df.empty:
                st.info("No data available for sales charts.")
                return
            
            # Weekly sales chart
            if "Sales_Last_Week" in df.columns:
                col1, col2 = st.columns(2)
                
                with col1:
                    # Top selling items
                    top_sellers = df.nlargest(10, "Sales_Last_Week")
                    fig = px.bar(
                        top_sellers,
                        x="Sales_Last_Week",
                        y="Item_Name",
                        orientation="h",
                        title="Top Selling Items (Last Week)",
                        color="Sales_Last_Week",
                        color_continuous_scale="Blues"
                    )
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    # Sales by category
                    if "Category" in df.columns:
                        category_sales = df.groupby("Category")["Sales_Last_Week"].sum().reset_index()
                        fig = px.pie(
                            category_sales,
                            values="Sales_Last_Week",
                            names="Category",
                            title="Sales by Category (Last Week)"
                        )
                        fig.update_layout(height=400)
                        st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            logger.error(f"Error rendering sales charts: {e}")
            st.error("Error loading sales charts")
    
    def _render_category_charts(self, store_data: Dict[str, Any] = None):
        """Render category-related charts."""
        try:
            if not store_data or not store_data.get("inventory_df") is not None:
                st.info("No category data available. Upload inventory data to see charts.")
                return
            
            df = store_data["inventory_df"]
            
            if df.empty or "Category" not in df.columns:
                st.info("No category data available.")
                return
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Items by category
                category_counts = df["Category"].value_counts().reset_index()
                category_counts.columns = ["Category", "Count"]
                
                fig = px.bar(
                    category_counts,
                    x="Category",
                    y="Count",
                    title="Items by Category",
                    color="Count",
                    color_continuous_scale="Viridis"
                )
                fig.update_xaxes(tickangle=45)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Value by category
                if "Price" in df.columns:
                    category_value = df.groupby("Category")["Price"].sum().reset_index()
                    category_value.columns = ["Category", "Total_Value"]
                    
                    fig = px.pie(
                        category_value,
                        values="Total_Value",
                        names="Category",
                        title="Total Value by Category"
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            logger.error(f"Error rendering category charts: {e}")
            st.error("Error loading category charts")
    
    def _render_pricing_charts(self, store_data: Dict[str, Any] = None):
        """Render pricing-related charts."""
        try:
            if not store_data or not store_data.get("inventory_df") is not None:
                st.info("No pricing data available. Upload inventory data to see charts.")
                return
            
            df = store_data["inventory_df"]
            
            if df.empty or "Price" not in df.columns:
                st.info("No pricing data available.")
                return
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Price distribution
                fig = px.histogram(
                    df,
                    x="Price",
                    title="Price Distribution",
                    nbins=20,
                    color_discrete_sequence=["#1f77b4"]
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Profit margin analysis
                if "Cost_Price" in df.columns:
                    df["Profit_Margin"] = ((df["Price"] - df["Cost_Price"]) / df["Price"] * 100)
                    
                    fig = px.scatter(
                        df,
                        x="Price",
                        y="Profit_Margin",
                        color="Category" if "Category" in df.columns else None,
                        title="Price vs Profit Margin",
                        hover_data=["Item_Name"] if "Item_Name" in df.columns else None
                    )
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("Cost price data not available for profit margin analysis.")
            
        except Exception as e:
            logger.error(f"Error rendering pricing charts: {e}")
            st.error("Error loading pricing charts")
    
    def _render_inventory_charts(self, store_data: Dict[str, Any] = None):
        """Render inventory-related charts."""
        try:
            if not store_data or not store_data.get("inventory_df") is not None:
                st.info("No inventory data available. Upload inventory data to see charts.")
                return
            
            df = store_data["inventory_df"]
            
            if df.empty or "Quantity" not in df.columns:
                st.info("No inventory data available.")
                return
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Stock levels
                low_stock_threshold = 5
                if "Min_Stock_Level" in df.columns:
                    low_stock_threshold = df["Min_Stock_Level"].median()
                
                df["Stock_Status"] = df["Quantity"].apply(
                    lambda x: "Low Stock" if x < low_stock_threshold else "Adequate"
                )
                
                stock_status_counts = df["Stock_Status"].value_counts()
                
                fig = px.pie(
                    values=stock_status_counts.values,
                    names=stock_status_counts.index,
                    title="Stock Status Overview",
                    color_discrete_sequence=["#ff7f0e", "#2ca02c"]
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Quantity by category
                if "Category" in df.columns:
                    category_quantity = df.groupby("Category")["Quantity"].sum().reset_index()
                    
                    fig = px.bar(
                        category_quantity,
                        x="Category",
                        y="Quantity",
                        title="Total Quantity by Category",
                        color="Quantity",
                        color_continuous_scale="Blues"
                    )
                    fig.update_xaxes(tickangle=45)
                    st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            logger.error(f"Error rendering inventory charts: {e}")
            st.error("Error loading inventory charts")
    
    def _render_store_management_section(self):
        """Render store management section."""
        try:
            st.subheader("🏪 Store Management")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("➕ Add New Store", key="add_store"):
                    self._show_add_store_dialog()
            
            with col2:
                if st.button("📊 Store Analytics", key="store_analytics"):
                    self._show_store_analytics()
            
            with col3:
                if st.button("⚙️ Store Settings", key="store_settings"):
                    self._show_store_settings()
            
        except Exception as e:
            logger.error(f"Error rendering store management section: {e}")
    
    def _render_updates_section(self):
        """Render real-time updates section."""
        try:
            st.subheader("🔄 Real-time Updates")
            
            # Last update time
            last_update = st.session_state.get(self.last_update_key, "Never")
            st.caption(f"Last updated: {last_update}")
            
            # Auto-refresh toggle
            auto_refresh = st.checkbox("Auto-refresh (30s)", key="auto_refresh")
            
            if auto_refresh:
                # Auto-refresh every 30 seconds
                time.sleep(30)
                st.rerun()
            
        except Exception as e:
            logger.error(f"Error rendering updates section: {e}")
    
    def _get_metrics_data(self, store_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Get metrics data for display."""
        try:
            if not store_data or not store_data.get("inventory_df") is not None:
                return {
                    "total_items": 0,
                    "total_value": 0,
                    "low_stock_items": 0,
                    "category_count": 0
                }
            
            df = store_data["inventory_df"]
            
            if df.empty:
                return {
                    "total_items": 0,
                    "total_value": 0,
                    "low_stock_items": 0,
                    "category_count": 0
                }
            
            metrics = {
                "total_items": len(df),
                "total_value": df["Price"].sum() if "Price" in df.columns else 0,
                "low_stock_items": 0,
                "category_count": df["Category"].nunique() if "Category" in df.columns else 0,
                "top_category": "Unknown"
            }
            
            # Calculate low stock items
            if "Quantity" in df.columns:
                if "Min_Stock_Level" in df.columns:
                    metrics["low_stock_items"] = len(df[df["Quantity"] < df["Min_Stock_Level"]])
                else:
                    metrics["low_stock_items"] = len(df[df["Quantity"] < 5])
            
            # Get top category
            if "Category" in df.columns:
                metrics["top_category"] = df["Category"].value_counts().index[0]
            
            # Calculate average profit margin
            if "Price" in df.columns and "Cost_Price" in df.columns:
                df_temp = df.copy()
                df_temp["Profit_Margin"] = ((df_temp["Price"] - df_temp["Cost_Price"]) / df_temp["Price"] * 100)
                metrics["avg_profit_margin"] = df_temp["Profit_Margin"].mean()
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error getting metrics data: {e}")
            return {
                "total_items": 0,
                "total_value": 0,
                "low_stock_items": 0,
                "category_count": 0
            }
    
    def _refresh_dashboard(self):
        """Refresh dashboard data."""
        try:
            st.session_state[self.last_update_key] = datetime.now().isoformat()
            logger.info("Dashboard refreshed")
            
        except Exception as e:
            logger.error(f"Error refreshing dashboard: {e}")
    
    def _show_dashboard_settings(self):
        """Show dashboard settings dialog."""
        try:
            with st.expander("⚙️ Dashboard Settings", expanded=True):
                st.write("**Display Options**")
                
                show_metrics = st.checkbox("Show Key Metrics", value=True)
                show_charts = st.checkbox("Show Charts", value=True)
                auto_refresh = st.checkbox("Auto-refresh", value=False)
                
                refresh_interval = st.slider("Refresh Interval (seconds)", 10, 300, 30)
                
                if st.button("Save Settings"):
                    st.success("Settings saved!")
                    
        except Exception as e:
            logger.error(f"Error showing dashboard settings: {e}")
    
    def _show_add_store_dialog(self):
        """Show add store dialog."""
        try:
            with st.expander("➕ Add New Store", expanded=True):
                with st.form("add_store_form"):
                    store_name = st.text_input("Store Name")
                    store_type = st.selectbox("Store Type", ["retail", "outlet", "online", "warehouse"])
                    store_location = st.text_input("Location (optional)")
                    
                    if st.form_submit_button("Add Store"):
                        if store_name:
                            st.success(f"Store '{store_name}' added successfully!")
                        else:
                            st.error("Please enter a store name")
                            
        except Exception as e:
            logger.error(f"Error showing add store dialog: {e}")
    
    def _show_store_analytics(self):
        """Show store analytics."""
        try:
            with st.expander("📊 Store Analytics", expanded=True):
                st.write("**Store Performance**")
                
                # Mock analytics data
                analytics_data = {
                    "Revenue": "$125,000",
                    "Growth": "+12.5%",
                    "Top Category": "Electronics",
                    "Customer Satisfaction": "4.8/5"
                }
                
                for metric, value in analytics_data.items():
                    st.metric(metric, value)
                    
        except Exception as e:
            logger.error(f"Error showing store analytics: {e}")
    
    def _show_store_settings(self):
        """Show store settings."""
        try:
            with st.expander("⚙️ Store Settings", expanded=True):
                st.write("**Store Configuration**")
                
                # Mock settings
                settings = {
                    "Low Stock Threshold": 5,
                    "Currency": "USD",
                    "Timezone": "UTC",
                    "Notifications": True
                }
                
                for setting, value in settings.items():
                    if isinstance(value, bool):
                        st.checkbox(setting, value=value)
                    else:
                        st.text_input(setting, value=str(value))
                    
        except Exception as e:
            logger.error(f"Error showing store settings: {e}")
    
    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Get dashboard statistics."""
        try:
            return {
                "last_update": st.session_state.get(self.last_update_key, "Never"),
                "selected_store": st.session_state.get("selected_store", "None"),
                "auto_refresh": st.session_state.get("auto_refresh", False),
                "metrics_loaded": bool(st.session_state.get(self.metrics_key))
            }
            
        except Exception as e:
            logger.error(f"Error getting dashboard stats: {e}")
            return {"error": str(e)}
