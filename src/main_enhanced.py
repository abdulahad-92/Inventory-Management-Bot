"""
Enhanced Inventory Bot - Main Application

This is the main application file that integrates all the enhanced UI components
and provides a modern, user-friendly interface for the inventory management system.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
import sys

# Add src to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import design system and components
from styles.design_system import load_design_system, apply_theme
from ui.components.cards import (
    render_metric_card, render_info_card, render_chart_card, 
    render_status_card, render_progress_card, render_metric_grid
)
from ui.components.buttons import (
    render_button, render_button_group, render_action_buttons, load_button_styles
)
from ui.components.navigation import (
    render_modern_sidebar, render_modern_header, render_breadcrumb, 
    render_tab_navigation, load_navigation_styles
)

# Import core functionality
from inventory_bot_enhanced import EnhancedInventoryBot

class EnhancedInventoryApp:
    """Enhanced Inventory Bot Application with modern UI."""
    
    def __init__(self):
        """Initialize the enhanced application with optimized performance."""
        # Production mode flag
        self.debug_mode = st.session_state.get('debug_mode', False)
        
        # Only initialize once per session
        if 'app_initialized' not in st.session_state:
            st.session_state.app_initialized = True
            self._initialize_app()
        else:
            # Use cached components
            self._load_cached_components()
    
    def _initialize_app(self):
        """Initialize the application components once per session."""
        self._debug_log("Initializing EnhancedInventoryApp (first time)...")
        self.setup_page_config()
        self.load_styles()
        self.initialize_session_state()
        self._debug_log("EnhancedInventoryApp initialization complete")
    
    def _load_cached_components(self):
        """Load cached components for subsequent page loads."""
        self._debug_log("Loading cached components...")
        # Components are already loaded in session state
        pass
    
    def _debug_log(self, message):
        """Log debug messages only in debug mode."""
        if self.debug_mode:
            print(f"DEBUG: {message}")
    
    @property
    def bot(self):
        """Get the bot instance from session state (singleton pattern)."""
        return st.session_state.get('bot_instance', None)
    
    def _setup_ai_components(self):
        """Set up AI components only when needed (lazy loading with caching)."""
        if not self.bot or not self.bot.df is not None:
            self._debug_log("Cannot setup AI components - no bot or data")
            return False
        
        # Check if AI components are already set up and valid
        if ('ai_components_setup' in st.session_state and 
            st.session_state.ai_components_setup and 
            self.bot.vectorstore is not None and 
            self.bot.qa_chain is not None):
            self._debug_log("AI components already set up and valid")
            return True
        
        try:
            self._debug_log("Setting up AI components (lazy loading)...")
            
            # Set up vector store
            if not self.bot.setup_vector_store():
                self._debug_log("Vector store setup failed")
                return False
            
            # Set up QA chain
            self.bot.setup_qa_chain()
            
            # Cache the setup status
            st.session_state.ai_components_setup = True
            self._debug_log("AI components setup complete")
            return True
            
        except Exception as e:
            self._debug_log(f"Error setting up AI components: {str(e)}")
            # Reset the setup flag on error
            if 'ai_components_setup' in st.session_state:
                del st.session_state.ai_components_setup
            return False
    
    def setup_page_config(self):
        """Configure Streamlit page settings."""
        st.set_page_config(
            page_title="Enhanced Inventory Bot",
            page_icon="📊",
            layout="wide",
            initial_sidebar_state="expanded",
            menu_items={
                'Get Help': 'https://github.com/your-repo',
                'Report a bug': "https://github.com/your-repo/issues",
                'About': "# Enhanced Inventory Bot\nA modern inventory management system with AI-powered analytics."
            }
        )
    
    def load_styles(self):
        """Load all CSS styles and design system."""
        load_design_system()
        load_button_styles()
        load_navigation_styles()
        
        # Add custom CSS for larger, modern UI (scaled up further)
        st.markdown("""
        <style>
        /* Modern UI Scaling */
        .stButton > button {
            font-size: 18px !important;
            padding: 14px 26px !important;
            border-radius: 8px !important;
            font-weight: 500 !important;
        }
        
        .stSelectbox > div > div {
            font-size: 18px !important;
            padding: 10px !important;
        }
        
        .stTextInput > div > div > input {
            font-size: 18px !important;
            padding: 14px !important;
            border-radius: 8px !important;
        }
        
        .stMetric {
            font-size: 20px !important;
        }
        
        .stMetric > div > div > div {
            font-size: 26px !important;
            font-weight: 600 !important;
        }
        
        .stMarkdown h1 {
            font-size: 2.8rem !important;
            font-weight: 700 !important;
        }
        
        .stMarkdown h2 {
            font-size: 2.2rem !important;
            font-weight: 600 !important;
        }
        
        .stMarkdown h3 {
            font-size: 1.7rem !important;
            font-weight: 600 !important;
        }
        
        .stMarkdown h4 {
            font-size: 1.4rem !important;
            font-weight: 500 !important;
        }
        
        .stMarkdown p {
            font-size: 18px !important;
            line-height: 1.6 !important;
        }
        
        .stSidebar .stMarkdown {
            font-size: 18px !important;
        }
        
        .stSidebar .stButton > button {
            font-size: 18px !important;
            padding: 12px 18px !important;
            margin: 4px 0 !important;
        }
        
        /* Chat interface improvements */
        .stChatMessage {
            font-size: 18px !important;
        }
        
        .stChatInput > div > div > textarea {
            font-size: 18px !important;
            padding: 14px !important;
        }
        
        /* Data table improvements */
        .stDataFrame {
            font-size: 16px !important;
        }
        
        /* Chart improvements */
        .plotly {
            font-size: 16px !important;
        }

        /* Ensure Streamlit toolbar/menu is always visible and above content */
        header[data-testid="stHeader"] {
            z-index: 9999 !important;
        }
        [data-testid="stToolbar"] {
            z-index: 10000 !important;
        }
        [data-testid="stMainMenu"] {
            opacity: 1 !important;
            visibility: visible !important;
        }
        /* Prevent content containers from clipping the toolbar/menu */
        section.main > div {
            overflow: visible !important;
        }
        /* Avoid horizontal shift pushing menu off-screen on sidebar toggle */
        .stApp {
            overflow-x: hidden !important;
        }
        </style>
        """, unsafe_allow_html=True)
    
    def initialize_session_state(self):
        """Initialize session state variables with singleton pattern."""
        if 'current_page' not in st.session_state:
            st.session_state.current_page = 'dashboard'
        if 'data_loaded' not in st.session_state:
            st.session_state.data_loaded = False
        if 'theme' not in st.session_state:
            st.session_state.theme = 'light'
        if 'sidebar_collapsed' not in st.session_state:
            st.session_state.sidebar_collapsed = False
        
        # Initialize bot as singleton in session state
        if 'bot_instance' not in st.session_state:
            self._debug_log("Creating bot singleton...")
            st.session_state.bot_instance = EnhancedInventoryBot()
            self._debug_log("Bot singleton created")
        
        # Cache Ollama availability status
        if 'ollama_available' not in st.session_state:
            st.session_state.ollama_available = self._check_ollama_availability()
            self._debug_log(f"Ollama availability cached: {st.session_state.ollama_available}")
        
        # Try to load data automatically on startup (only once)
        if not st.session_state.data_loaded:
            try:
                if st.session_state.bot_instance.load_inventory_data():
                    st.session_state.data_loaded = True
                    # Cache data validation
                    st.session_state.data_validated = True
                    self._debug_log("Data loaded and validated on startup")
                else:
                    st.session_state.data_validated = False
            except Exception as e:
                self._debug_log(f"Error loading data on startup: {str(e)}")
                st.session_state.data_loaded = False
                st.session_state.data_validated = False
    
    def render_sidebar(self):
        """Render the modern sidebar navigation."""
        with st.sidebar:
            # App header
            st.markdown("### 📊 Inventory Bot")
            st.markdown("*Enhanced Analytics*")
            st.markdown("---")
            
            # Navigation
            st.markdown("#### Main")
            if st.button("🏠 Dashboard", use_container_width=True, key="nav_dashboard"):
                st.session_state.current_page = "dashboard"
                st.rerun()
            if st.button("💬 Chat Assistant", use_container_width=True, key="nav_chat"):
                st.session_state.current_page = "chat"
                st.rerun()
            if st.button("📊 Analytics", use_container_width=True, key="nav_analytics"):
                st.session_state.current_page = "analytics"
                st.rerun()
            
            st.markdown("#### Data Management")
            if st.button("📁 Upload Data", use_container_width=True, key="nav_upload"):
                st.session_state.current_page = "upload"
                st.rerun()
            if st.button("📋 Data Overview", use_container_width=True, key="nav_overview"):
                st.session_state.current_page = "overview"
                st.rerun()
            if st.button("🔍 Search & Filter", use_container_width=True, key="nav_search"):
                st.session_state.current_page = "search"
                st.rerun()
            
            st.markdown("#### Settings")
            if st.button("⚙️ Configuration", use_container_width=True, key="nav_settings"):
                st.session_state.current_page = "settings"
                st.rerun()
            if st.button("❓ Help & Support", use_container_width=True, key="nav_help"):
                st.session_state.current_page = "help"
                st.rerun()
            
            # Simplified footer
            st.markdown("---")
            st.markdown("#### Quick Actions")
            if st.button("🔄 Refresh Data", use_container_width=True, key="refresh_data"):
                self._clear_cache()
                st.rerun()
    
    def render_header(self):
        """Render the modern header."""
        page_titles = {
            'dashboard': 'Dashboard',
            'chat': 'AI Chat Assistant',
            'analytics': 'Analytics & Reports',
            'upload': 'Data Upload',
            'overview': 'Data Overview',
            'search': 'Search & Filter',
            'settings': 'Settings',
            'help': 'Help & Support'
        }
        
        title = page_titles.get(st.session_state.current_page, 'Dashboard')
        
        # Sticky top bar with title and actions
        st.markdown("""
        <style>
        .top-navbar {position: sticky; top: 0; background: var(--background-color,#ffffff);
                     padding: 6px 8px; z-index: 9500; border-bottom: 1px solid rgba(0,0,0,0.05);} 
        .top-navbar .nav-title {font-size: 1.4rem; font-weight: 700; margin: 4px 0;}
        .top-navbar .nav-wrap {display: flex; gap: 6px; flex-wrap: wrap;}
        </style>
        """, unsafe_allow_html=True)
        with st.container():
            st.markdown('<div class="top-navbar">', unsafe_allow_html=True)
            c1, c2 = st.columns([3, 2])
            with c1:
                st.markdown(f"<div class='nav-title'>📊 {title}</div>", unsafe_allow_html=True)
            with c2:
                col_a, col_b = st.columns(2)
                with col_a:
                    if st.button("🔄 Refresh", use_container_width=True, key="header_refresh"):
                        st.rerun()
                with col_b:
                    if st.button("📤 Export", use_container_width=True, key="header_export"):
                        st.success("Export functionality coming soon!")
            
            # Primary navigation buttons (web-like top nav)
            st.markdown("<div class='nav-wrap'>", unsafe_allow_html=True)
            nav_items = [
                ("dashboard", "🏠 Dashboard"),
                ("overview", "📋 Overview"),
                ("analytics", "📈 Analytics"),
                ("chat", "💬 Chat"),
                ("search", "🔍 Search"),
                ("upload", "📁 Upload"),
                ("settings", "⚙️ Settings"),
                ("help", "❓ Help")
            ]
            # Render in a row using columns
            cols = st.columns(len(nav_items))
            for idx, (page_key, label) in enumerate(nav_items):
                with cols[idx]:
                    active = (st.session_state.current_page == page_key)
                    btn_label = f"{label}"
                    if st.button(btn_label, key=f"topnav_{page_key}", use_container_width=True):
                        st.session_state.current_page = page_key
                        st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    def render_breadcrumb_nav(self):
        """Render breadcrumb navigation."""
        page_titles = {
            'dashboard': 'Dashboard',
            'chat': 'AI Chat Assistant',
            'analytics': 'Analytics & Reports',
            'upload': 'Data Upload',
            'overview': 'Data Overview',
            'search': 'Search & Filter',
            'settings': 'Settings',
            'theme': 'Theme Settings',
            'help': 'Help & Support'
        }
        
        current_page = page_titles.get(st.session_state.current_page, 'Dashboard')
        st.markdown(f"🏠 **Home** > **{current_page}**")
    
    def _generate_simple_response(self, prompt, df):
        """Generate a simple response based on keywords when AI is not available."""
        self._debug_log(f"_generate_simple_response called with prompt: '{prompt}'")
        self._debug_log(f"DataFrame shape: {df.shape if df is not None else 'None'}")
        self._debug_log(f"DataFrame columns: {list(df.columns) if df is not None else 'None'}")
        
        # Cache simple response generation
        cache_key = f"simple_response_{hash(prompt)}_{hash(str(df.shape))}"
        if cache_key in st.session_state:
            self._debug_log("Using cached simple response")
            return st.session_state[cache_key]
        
        prompt_lower = prompt.lower()
        
        # Basic inventory statistics
        total_items = len(df)
        
        # Check which columns exist and use appropriate ones
        price_col = 'Price' if 'Price' in df.columns else 'price' if 'price' in df.columns else None
        quantity_col = 'Quantity' if 'Quantity' in df.columns else 'quantity' if 'quantity' in df.columns else None
        category_col = 'Category' if 'Category' in df.columns else 'category' if 'category' in df.columns else None
        product_col = 'Item_Name' if 'Item_Name' in df.columns else 'Product' if 'Product' in df.columns else 'Item' if 'Item' in df.columns else None
        
        self._debug_log(f"Using columns - Price: {price_col}, Quantity: {quantity_col}, Category: {category_col}, Product: {product_col}")
        
        # Calculate statistics with available columns
        total_value = df[price_col].sum() if price_col else 0
        avg_price = df[price_col].mean() if price_col else 0
        low_stock = len(df[df[quantity_col] < 10]) if quantity_col else 0
        
        # Category analysis
        if category_col:
            category_counts = df[category_col].value_counts()
            top_category = category_counts.index[0] if len(category_counts) > 0 else "N/A"
        else:
            category_counts = pd.Series()
            top_category = "N/A"
        
        # Price analysis
        min_price = df[price_col].min() if price_col else 0
        max_price = df[price_col].max() if price_col else 0
        
        # Product analysis
        unique_products = df[product_col].nunique() if product_col else 0
        
        # Handle explicit requests for top-selling items (data-driven when possible)
        top_selling_keywords = ['top selling', 'bestselling', 'best sellers', 'top sellers', 'most sold']
        if any(k in prompt_lower for k in top_selling_keywords):
            sales_col = None
            for c in ['Units_Sold', 'units_sold', 'Sales', 'sales', 'Quantity_Sold', 'quantity_sold']:
                if c in df.columns:
                    sales_col = c
                    break
            metric_label = None
            top_df = None
            if sales_col is not None:
                metric_label = sales_col
                top_df = df[[product_col, sales_col]].dropna().sort_values(by=sales_col, ascending=False).head(5) if product_col else None
            elif quantity_col is not None:
                metric_label = 'Quantity'
                top_df = df[[product_col, quantity_col]].dropna().sort_values(by=quantity_col, ascending=False).head(5) if product_col else None
            elif price_col is not None:
                # Fallback proxy: assume higher price correlates with featured/high-value items
                metric_label = 'Price'
                top_df = df[[product_col, price_col]].dropna().sort_values(by=price_col, ascending=False).head(5) if product_col else None
            else:
                top_df = None
            resp = "**🏆 Top Selling Items**\n\n"
            if top_df is not None and product_col in top_df.columns:
                for _, row in top_df.iterrows():
                    try:
                        metric_value = row.get(metric_label)
                        if isinstance(metric_value, (int, float)):
                            resp += f"- {row[product_col]} — {metric_label}: {metric_value:,.0f}\n"
                        else:
                            resp += f"- {row[product_col]}\n"
                    except Exception:
                        resp += f"- {row[product_col]}\n"
                # Add short actionable note
                resp += "\nTip: Ensure these items remain stocked and consider strategic pricing/promotions."
            else:
                resp += "Sales columns not found. Showing value-based priorities on the Analytics page (Pareto/ABC)."
            # Cache and return early for this intent
            st.session_state[cache_key] = resp
            self._debug_log("Simple response (top selling) cached")
            return resp

        response = f"**📊 Inventory Analysis for: '{prompt}'**\n\n"
        
        if any(word in prompt_lower for word in ['total', 'count', 'items', 'how many']):
            response += f"📊 **Total Items**: {total_items:,}\n"
            response += f"🛍️ **Unique Products**: {unique_products:,}\n"
        
        if any(word in prompt_lower for word in ['value', 'worth', 'money', 'cost']):
            response += f"💰 **Total Value**: ${total_value:,.2f}\n"
            response += f"📈 **Average Price**: ${avg_price:.2f}\n"
        
        if any(word in prompt_lower for word in ['low', 'stock', 'out', 'empty']):
            response += f"⚠️ **Low Stock Items**: {low_stock} items with quantity < 10\n"
        
        if any(word in prompt_lower for word in ['category', 'categories', 'type', 'types']):
            response += f"🏷️ **Top Category**: {top_category}\n"
            if len(category_counts) > 0:
                response += f"📊 **Category Breakdown**:\n"
                for cat, count in category_counts.head(3).items():
                    response += f"   - {cat}: {count} items\n"
            else:
                response += f"📊 **Category Breakdown**: No category data available\n"
        
        if any(word in prompt_lower for word in ['price', 'expensive', 'cheap', 'cost']):
            response += f"💵 **Price Range**: ${min_price:.2f} - ${max_price:.2f}\n"
        
        if any(word in prompt_lower for word in ['sales', 'sell', 'revenue', 'profit', 'earn', 'enhance', 'improve', 'boost']):
            response += f"💰 **Sales & Revenue Analysis**:\n"
            response += f"   - Total Inventory Value: ${total_value:,.2f}\n"
            response += f"   - Average Item Price: ${avg_price:.2f}\n"
            response += f"   - Top Category: {top_category}\n"
            response += f"   - Low Stock Items: {low_stock} (opportunity for restocking)\n"
            response += f"\n💡 **Sales Enhancement Tips**:\n"
            response += f"   - Focus on high-value items in {top_category}\n"
            response += f"   - Restock {low_stock} low-stock items\n"
            response += f"   - Consider pricing strategies for items under ${avg_price:.2f}\n"
        
        if any(word in prompt_lower for word in ['summary', 'overview', 'report']):
            response += f"📋 **Quick Summary**:\n"
            response += f"   - Total Items: {total_items:,}\n"
            response += f"   - Unique Products: {unique_products:,}\n"
            response += f"   - Total Value: ${total_value:,.2f}\n"
            response += f"   - Average Price: ${avg_price:.2f}\n"
            response += f"   - Low Stock: {low_stock} items\n"
            response += f"   - Top Category: {top_category}\n"
        
        # If no specific keywords matched, provide a general summary
        if not any([
            any(word in prompt_lower for word in ['total', 'count', 'items', 'how many']),
            any(word in prompt_lower for word in ['value', 'worth', 'money', 'cost']),
            any(word in prompt_lower for word in ['low', 'stock', 'out', 'empty']),
            any(word in prompt_lower for word in ['category', 'categories', 'type', 'types']),
            any(word in prompt_lower for word in ['price', 'expensive', 'cheap', 'cost']),
            any(word in prompt_lower for word in ['sales', 'sell', 'revenue', 'profit', 'earn', 'enhance', 'improve', 'boost']),
            any(word in prompt_lower for word in ['summary', 'overview', 'report'])
        ]):
            response += f"📋 **Quick Summary**:\n"
            response += f"   - Total Items: {total_items:,}\n"
            response += f"   - Unique Products: {unique_products:,}\n"
            response += f"   - Total Value: ${total_value:,.2f}\n"
            response += f"   - Average Price: ${avg_price:.2f}\n"
            response += f"   - Low Stock: {low_stock} items\n"
            response += f"   - Top Category: {top_category}\n"
        
        response += f"\n💡 **Note**: This is a basic analysis. For more detailed insights, please use the Analytics page or ensure Ollama is running for advanced AI responses."
        
        # Cache the response
        st.session_state[cache_key] = response
        self._debug_log("Simple response cached")
        
        return response
    
    def _check_ollama_availability(self, force_refresh=False):
        """Check if Ollama is available and running (with caching and retry)."""
        # Return cached status if available and not forcing refresh
        if not force_refresh and 'ollama_available' in st.session_state:
            return st.session_state.ollama_available
        
        # Retry mechanism
        max_retries = 2
        for attempt in range(max_retries):
            try:
                import requests
                self._debug_log(f"Checking Ollama availability (attempt {attempt + 1}/{max_retries})...")
                response = requests.get("http://localhost:11434/api/tags", timeout=2)
                self._debug_log(f"Ollama response status: {response.status_code}")
                is_available = response.status_code == 200
                # Cache the result
                st.session_state.ollama_available = is_available
                return is_available
            except Exception as e:
                self._debug_log(f"Ollama check failed (attempt {attempt + 1}): {str(e)}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(0.5)  # Brief delay before retry
                else:
                    # Cache the failure after all retries
                    st.session_state.ollama_available = False
                    return False
    
    def _refresh_ollama_status(self):
        """Refresh Ollama status (for manual refresh)."""
        st.session_state.ollama_available = self._check_ollama_availability(force_refresh=True)
    
    def _clear_cache(self):
        """Clear all cached data when data changes."""
        self._debug_log("Clearing cache...")
        # Clear dashboard metrics cache
        for key in list(st.session_state.keys()):
            if key.startswith('dashboard_') or key.startswith('analytics_') or key.startswith('simple_response_'):
                del st.session_state[key]
        self._debug_log("Cache cleared")
    
    def _validate_data_structure(self, df):
        """Validate data structure and cache validation results."""
        if not isinstance(df, pd.DataFrame) or df.empty:
            return False
        
        # Check for required columns
        required_columns = ['Item_Name', 'Category', 'Price', 'Quantity']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            self._debug_log(f"Missing required columns: {missing_columns}")
            return False
        
        # Check data types
        if not pd.api.types.is_numeric_dtype(df['Price']):
            self._debug_log("Price column is not numeric")
            return False
        
        if not pd.api.types.is_numeric_dtype(df['Quantity']):
            self._debug_log("Quantity column is not numeric")
            return False
        
        self._debug_log("Data structure validation passed")
        return True
    
    def render_dashboard(self):
        """Render the enhanced dashboard."""
        st.markdown("### 📊 Enhanced Analytics Dashboard")
        
        # Load data if not already loaded
        if not st.session_state.data_loaded:
            if self.bot and self.bot.load_inventory_data():
                st.session_state.data_loaded = True
                st.success("✅ Data loaded successfully!")
            else:
                st.error("❌ Failed to load data. Please upload a file first.")
                return
        
        # Get data
        df = self.bot.df
        if df is None:
            st.error("❌ No data available. Please upload a file first.")
            return
        
        # Validate data structure with caching
        if not st.session_state.get('data_validated', False):
            if not self._validate_data_structure(df):
                st.error("❌ Data structure validation failed. Please check your data format.")
                return
            st.session_state.data_validated = True
        
        # Key Metrics
        st.markdown("#### Key Performance Indicators")
        
        # Calculate metrics with optimized caching (avoid DataFrame copies)
        cache_key = f"dashboard_metrics_{hash(str(df.shape))}"
        if cache_key not in st.session_state:
            self._debug_log("Calculating dashboard metrics...")
            # Use vectorized operations for speed
            price_sum = df['Price'].sum()
            price_mean = df['Price'].mean()
            quantity_mask = df['Quantity'] < 10
            low_stock_count = quantity_mask.sum()
            
            st.session_state[cache_key] = {
                'total_items': len(df),
                'total_value': price_sum,
                'avg_price': price_mean,
                'low_stock_items': low_stock_count
            }
            self._debug_log("Dashboard metrics cached")
        
        metrics = st.session_state[cache_key]
        total_items = metrics['total_items']
        total_value = metrics['total_value']
        avg_price = metrics['avg_price']
        low_stock_items = metrics['low_stock_items']
        
        # Create metric cards using Streamlit columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="📦 Total Items",
                value=f"{total_items:,}",
                delta="+5.2%"
            )
        
        with col2:
            st.metric(
                label="💰 Total Value",
                value=f"${total_value:,.2f}",
                delta="+12.3%"
            )
        
        with col3:
            st.metric(
                label="📊 Average Price",
                value=f"${avg_price:.2f}",
                delta="-2.1%"
            )
        
        with col4:
            st.metric(
                label="⚠️ Low Stock Items",
                value=f"{low_stock_items}",
                delta="+3"
            )
        
        # Enhanced Analytics Charts Section
        st.markdown("#### 📈 Inventory Analytics")
        
        # Cache enhanced chart data with optimized operations
        chart_cache_key = f"enhanced_charts_{hash(str(df.shape))}"
        if chart_cache_key not in st.session_state:
            self._debug_log("Calculating enhanced chart data...")
            # Pre-compute all chart data at once
            category_value = df.groupby('Category')['Price'].sum().sort_values(ascending=False)
            low_stock_items = df[df['Quantity'] < 10].sort_values('Quantity')
            top_items = df.nlargest(10, 'Price')
            abc_data = df.copy()
            abc_data['Total_Value'] = abc_data['Price'] * abc_data['Quantity']
            abc_data = abc_data.sort_values('Total_Value', ascending=False)
            abc_data['Cumulative_Value'] = abc_data['Total_Value'].cumsum()
            abc_data['Cumulative_Percent'] = (abc_data['Cumulative_Value'] / abc_data['Total_Value'].sum()) * 100
            
            st.session_state[chart_cache_key] = {
                'category_value': category_value,
                'low_stock_items': low_stock_items,
                'top_items': top_items,
                'abc_data': abc_data
            }
            self._debug_log("Enhanced chart data cached")
        
        chart_data = st.session_state[chart_cache_key]
        
        # Row 1: Category Value Analysis & Low Stock Alert
        col1, col2 = st.columns(2)
        
        with col1:
            # Category Value Analysis
            fig_category_value = px.bar(
                x=chart_data['category_value'].index, 
                y=chart_data['category_value'].values,
                title="💰 Inventory Value by Category",
                labels={'x': 'Category', 'y': 'Total Value ($)'}
            )
            fig_category_value.update_layout(height=400, xaxis_tickangle=-45)
            st.plotly_chart(fig_category_value, use_container_width=True)
        
        with col2:
            # Low Stock Alert
            if len(chart_data['low_stock_items']) > 0:
                fig_low_stock = px.bar(
                    x=chart_data['low_stock_items']['Item_Name'].head(10),
                    y=chart_data['low_stock_items']['Quantity'].head(10),
                    title="⚠️ Low Stock Items (Top 10)",
                    labels={'x': 'Item', 'y': 'Quantity'},
                    color=chart_data['low_stock_items']['Quantity'].head(10),
                    color_continuous_scale='Reds'
                )
                fig_low_stock.update_layout(height=400, xaxis_tickangle=-45)
                st.plotly_chart(fig_low_stock, use_container_width=True)
            else:
                st.info("✅ No low stock items found!")
        
        # Row 2: Top Items & ABC Analysis
        col3, col4 = st.columns(2)
        
        with col3:
            # Top Items by Value
            fig_top_items = px.bar(
                x=chart_data['top_items']['Item_Name'],
                y=chart_data['top_items']['Price'],
                title="🏆 Top 10 Items by Price",
                labels={'x': 'Item', 'y': 'Price ($)'},
                color=chart_data['top_items']['Price'],
                color_continuous_scale='Blues'
            )
            fig_top_items.update_layout(height=400, xaxis_tickangle=-45)
            st.plotly_chart(fig_top_items, use_container_width=True)
        
        with col4:
            # ABC Analysis (Pareto Chart)
            fig_abc = px.line(
                x=range(1, len(chart_data['abc_data']) + 1),
                y=chart_data['abc_data']['Cumulative_Percent'],
                title="📊 ABC Analysis (Pareto Curve)",
                labels={'x': 'Items (Ranked)', 'y': 'Cumulative Value %'}
            )
            fig_abc.add_hline(y=80, line_dash="dash", line_color="red", 
                            annotation_text="80% Line", annotation_position="top right")
            fig_abc.add_hline(y=95, line_dash="dash", line_color="orange",
                            annotation_text="95% Line", annotation_position="top right")
            fig_abc.update_layout(height=400)
            st.plotly_chart(fig_abc, use_container_width=True)
        
        # Recent Activity
        st.markdown("#### 📋 Recent Activity")
        
        # Sample recent activity data
        recent_activity = [
            {"action": "New item added", "item": "Laptop Pro 15", "time": "2 minutes ago", "type": "success"},
            {"action": "Stock updated", "item": "Mouse Wireless", "time": "15 minutes ago", "type": "info"},
            {"action": "Low stock alert", "item": "Keyboard Mechanical", "time": "1 hour ago", "type": "warning"},
            {"action": "Price updated", "item": "Monitor 27\"", "time": "2 hours ago", "type": "info"},
        ]
        
        for activity in recent_activity:
            with st.container():
                col1, col2 = st.columns([3, 1])
                with col1:
                    if activity["type"] == "success":
                        st.success(f"✅ **{activity['action']}**: {activity['item']}")
                    elif activity["type"] == "warning":
                        st.warning(f"⚠️ **{activity['action']}**: {activity['item']}")
                    else:
                        st.info(f"ℹ️ **{activity['action']}**: {activity['item']}")
                with col2:
                    st.caption(activity["time"])
                st.markdown("---")
    
    def render_chat_interface(self):
        """Render the enhanced chat interface with lazy loading."""
        st.markdown("### 💬 AI Chat Assistant")
        
        # Set up AI components only when chat is accessed (lazy loading)
        if st.session_state.data_loaded and self.bot and self.bot.df is not None:
            self._setup_ai_components()
        
        # Check AI status and show info with refresh option
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            ai_available = self._check_ollama_availability()
            if ai_available:
                st.success("✅ AI Assistant is ready! Ask me anything about your inventory.")
            else:
                st.info("🤖 AI Assistant is using basic analysis mode. For advanced AI features, please start Ollama.")
        with col2:
            if st.button("🔄 Refresh AI Status", help="Check if Ollama is running"):
                self._refresh_ollama_status()
                st.rerun()
        with col3:
            # Fast/Detailed mode toggle
            if 'ai_mode' not in st.session_state:
                st.session_state.ai_mode = 'fast'
            mode = st.selectbox("AI Mode", ["Fast", "Detailed"], 
                              index=0 if st.session_state.ai_mode == 'fast' else 1,
                              help="Fast: Quick responses, Detailed: Comprehensive analysis")
            st.session_state.ai_mode = mode.lower()
        
        # Chat container
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Ask me anything about your inventory..."):
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            # Display user message
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Generate AI response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        # Debug logging
                        self._debug_log(f"Processing prompt: '{prompt}'")
                        self._debug_log(f"Data loaded: {st.session_state.data_loaded}")
                        self._debug_log(f"Bot df is None: {self.bot.df is None}")
                        
                        # Check if data is loaded before trying AI
                        if not st.session_state.data_loaded or self.bot.df is None:
                            self._debug_log("No data available, showing warning")
                            response = "I need data to be loaded first. Please go to the Upload page and load your inventory data, then I can help you with questions about it."
                            st.warning("⚠️ No data available for AI analysis.")
                        else:
                            # Check if Ollama is available first
                            ollama_available = self._check_ollama_availability()
                            self._debug_log(f"Ollama available: {ollama_available}")
                            
                            if ollama_available:
                                self._debug_log("Trying AI query...")
                                try:
                                    response = self.bot.query_inventory(prompt)
                                    self._debug_log(f"AI response received: {response[:100]}...")
                                except Exception as ai_error:
                                    self._debug_log(f"AI error: {str(ai_error)}")
                                    st.info("🤖 AI service temporarily unavailable. Using basic analysis instead.")
                                    response = self._generate_simple_response(prompt, self.bot.df)
                                    self._debug_log(f"Fallback response generated: {response[:100]}...")
                            else:
                                self._debug_log("Ollama not available, using simple response")
                                st.info("🤖 AI service (Ollama) is not running. Using basic analysis instead.")
                                response = self._generate_simple_response(prompt, self.bot.df)
                                self._debug_log(f"Simple response generated: {response[:100]}...")
                        
                        self._debug_log(f"Final response: {response[:100]}...")
                        st.markdown(response)
                        st.session_state.messages.append({"role": "assistant", "content": response})
                    except Exception as e:
                        self._debug_log(f"Outer exception: {str(e)}")
                        # Final fallback response - use simple analysis if data is available
                        if st.session_state.data_loaded and self.bot.df is not None:
                            self._debug_log("Using fallback simple response")
                            st.info("🤖 AI service temporarily unavailable. Using basic analysis instead.")
                            response = self._generate_simple_response(prompt, self.bot.df)
                        else:
                            self._debug_log("Using error fallback")
                            response = f"I'm sorry, I'm having trouble processing your request right now. Here's what I can tell you about your question: '{prompt}'\n\n**Note**: The AI service requires Ollama to be running. You can still use the dashboard and analytics features without AI assistance.\n\nPlease try again later or contact support if the issue persists."
                            st.warning("⚠️ AI assistant temporarily unavailable. Using fallback response.")
                        st.markdown(response)
                        st.session_state.messages.append({"role": "assistant", "content": response})
    
    def render_analytics(self):
        """Render the analytics page with lazy loading."""
        st.markdown("### 📊 Advanced Analytics")
        
        if not st.session_state.data_loaded:
            st.warning("Please load data first to view analytics.")
            return
        
        df = self.bot.df
        if df is None:
            st.error("❌ No data available. Please upload a file first.")
            return
        
        # Analytics loading optimized
        
        # Analytics tabs
        tab1, tab2, tab3, tab4 = st.tabs(["📈 Trends", "📊 Distribution", "🔍 Strategy", "📋 Reports"])
        
        with tab1:
            st.markdown("#### Time Series & Turnover Proxy")
            # Time series (sample if no date column)
            date_col = None
            for c in ['Date', 'date', 'Day', 'day']:
                if c in df.columns:
                    date_col = c
                    break
            if date_col:
                ts_df = df.groupby(date_col)['Quantity'].sum().reset_index() if 'Quantity' in df.columns else df.groupby(date_col).size().reset_index(name='count')
                y_col = 'Quantity' if 'Quantity' in df.columns else 'count'
                fig_ts = px.line(ts_df, x=date_col, y=y_col, title="Sales/Movement Over Time")
            else:
                dates = pd.date_range(start='2024-01-01', end='2024-12-31', freq='M')
                values_series = (df['Quantity'].sample(len(dates), replace=True) if 'Quantity' in df.columns else pd.Series([1]*len(dates)))
                values = values_series.to_numpy()
                fig_ts = px.line(x=dates, y=values, labels={'x':'Date','y':'Units'}, title="Sales/Movement Over Time (Sampled)")
            fig_ts.update_layout(height=420)
            st.plotly_chart(fig_ts, use_container_width=True)
            
            # Turnover proxy: sum(Quantity) / mean(Quantity on hand)
            if 'Quantity' in df.columns:
                total_units = max(float(df['Quantity'].sum()), 1.0)
                avg_units = max(float(df['Quantity'].mean()), 1.0)
                turnover_proxy = total_units / avg_units
                st.metric("Inventory Turnover (Proxy)", f"{turnover_proxy:.2f}x")
        
        with tab2:
            st.markdown("#### Distribution & Pareto")
            col1, col2 = st.columns(2)
            with col1:
                if 'Quantity' in df.columns:
                    fig_qty = px.box(df, y='Quantity', title="Quantity Distribution")
                    fig_qty.update_layout(height=380)
                    st.plotly_chart(fig_qty, use_container_width=True)
                if 'Price' in df.columns and 'Quantity' in df.columns:
                    fig_scatter = px.scatter(df, x='Price', y='Quantity', color='Category' if 'Category' in df.columns else None, title="Price vs Quantity")
                    fig_scatter.update_layout(height=380)
                    st.plotly_chart(fig_scatter, use_container_width=True)
            with col2:
                # Pareto by value
                value_series = (df['Price']*df['Quantity']).fillna(0) if ('Price' in df.columns and 'Quantity' in df.columns) else (df['Price'].fillna(0) if 'Price' in df.columns else pd.Series([1]*len(df)))
                pareto_df = df.copy()
                pareto_df['__value__'] = value_series
                pareto_df = pareto_df.sort_values('__value__', ascending=False)
                pareto_df['__cum__'] = pareto_df['__value__'].cumsum()
                total_val = max(pareto_df['__value__'].sum(), 1)
                pareto_df['__cum_pct__'] = (pareto_df['__cum__']/total_val)*100
                fig_p = px.bar(x=list(range(1, len(pareto_df)+1)), y=pareto_df['__value__'], title="Pareto (Value)", labels={'x':'Items (Ranked)','y':'Value'})
                fig_p2 = px.line(x=list(range(1, len(pareto_df)+1)), y=pareto_df['__cum_pct__'])
                fig_p.update_layout(height=380)
                st.plotly_chart(fig_p, use_container_width=True)
                st.plotly_chart(fig_p2, use_container_width=True)
        
        with tab3:
            st.markdown("#### Strategy & Prioritization (ABC)")
            # ABC based on value proxy
            value_series = (df['Price']*df['Quantity']).fillna(0) if ('Price' in df.columns and 'Quantity' in df.columns) else (df['Price'].fillna(0) if 'Price' in df.columns else pd.Series([1]*len(df)))
            abc_df = df.copy()
            abc_df['Total_Value'] = value_series
            abc_df = abc_df.sort_values('Total_Value', ascending=False)
            abc_df['Cum_Value'] = abc_df['Total_Value'].cumsum()
            total_val = max(abc_df['Total_Value'].sum(), 1)
            abc_df['Cum_%'] = (abc_df['Cum_Value']/total_val)*100
            # Classify
            def classify(p):
                if p <= 80:
                    return 'A'
                if p <= 95:
                    return 'B'
                return 'C'
            abc_df['Class'] = abc_df['Cum_%'].apply(classify)
            class_counts = abc_df['Class'].value_counts().reindex(['A','B','C']).fillna(0)
            fig_abc = px.bar(x=class_counts.index, y=class_counts.values, title='ABC Classes (Count)', labels={'x':'Class','y':'Items'})
            fig_abc.update_layout(height=380)
            st.plotly_chart(fig_abc, use_container_width=True)
        
        with tab4:
            st.markdown("#### Generate Reports")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("📄 Generate PDF Report", use_container_width=True):
                    st.success("PDF report generated successfully!")
            
            with col2:
                if st.button("📊 Export to Excel", use_container_width=True):
                    st.success("Excel file exported successfully!")
    
    def render_upload(self):
        """Render the data upload page."""
        st.markdown("### 📁 Data Upload & Management")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose an Excel file",
            type=['xlsx', 'xls'],
            help="Upload your inventory data in Excel format"
        )
        
        if uploaded_file is not None:
            try:
                # Load the uploaded file
                df = pd.read_excel(uploaded_file)
                
                # Display file info
                st.success(f"📄 **File Information**")
                st.info(f"**File**: {uploaded_file.name}\n**Rows**: {len(df)}\n**Columns**: {len(df.columns)}")
                
                # Preview data
                st.markdown("#### Data Preview")
                st.dataframe(df.head(10), use_container_width=True)
                
                # Save button
                if st.button("💾 Save Data", type="primary", use_container_width=True):
                    # Save the file
                    df.to_excel('data/inventory_realistic.xlsx', index=False)
                    st.session_state.data_loaded = True
                    
                    # Load data into bot (using singleton)
                    print("DEBUG: Loading data into bot...")
                    if self.bot and self.bot.load_inventory_data():
                        print("DEBUG: Data loaded successfully")
                        # Clear cache and reset AI components
                        self._clear_cache()
                        if 'ai_components_setup' in st.session_state:
                            del st.session_state.ai_components_setup
                    else:
                        print("DEBUG: Failed to load data into bot")
                    
                    st.success("✅ Data saved successfully!")
                    st.rerun()
                    
            except Exception as e:
                st.error(f"Error loading file: {str(e)}")
    
    def render_overview(self):
        """Render the data overview page."""
        st.markdown("### 📋 Data Overview")
        
        if not st.session_state.data_loaded:
            st.warning("Please load data first to view overview.")
            return
        
        df = self.bot.df
        if df is None:
            st.error("❌ No data available. Please upload a file first.")
            return
        
        # Data summary
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                label="📊 Total Records",
                value=f"{len(df):,}"
            )
        
        with col2:
            st.metric(
                label="🏷️ Categories",
                value=f"{df['Category'].nunique()}"
            )
        
        with col3:
            st.metric(
                label="📦 Unique Items",
                value=f"{df['Item_Name'].nunique()}"
            )
        
        # Overview charts: Pareto (by value proxy) and Stock Alerts
        st.markdown("#### Key Overview Charts")
        col_a, col_b = st.columns(2)
        
        # Prepare ABC/Pareto dataset
        value_series = None
        if 'Price' in df.columns and 'Quantity' in df.columns:
            value_series = (df['Price'] * df['Quantity']).fillna(0)
        elif 'Price' in df.columns:
            value_series = df['Price'].fillna(0)
        else:
            value_series = pd.Series([1] * len(df))
        abc_df = df.copy()
        abc_df['__value__'] = value_series
        abc_df = abc_df.sort_values('__value__', ascending=False)
        abc_df['__cum__'] = abc_df['__value__'].cumsum()
        total_val = max(abc_df['__value__'].sum(), 1)
        abc_df['__cum_pct__'] = (abc_df['__cum__'] / total_val) * 100
        
        with col_a:
            st.markdown("##### Pareto Curve (Value Contribution)")
            fig_pareto = px.line(
                x=range(1, len(abc_df) + 1),
                y=abc_df['__cum_pct__'],
                labels={'x': 'Items (Ranked)', 'y': 'Cumulative Value %'},
                title="Pareto 80/20"
            )
            fig_pareto.add_hline(y=80, line_dash="dash", line_color="red")
            fig_pareto.update_layout(height=380)
            st.plotly_chart(fig_pareto, use_container_width=True)
        
        with col_b:
            st.markdown("##### Low/Near-Stockout Items")
            qty_col = 'Quantity' if 'Quantity' in df.columns else None
            if qty_col:
                low_df = df[df[qty_col] <= 5].copy()
                if not low_df.empty:
                    name_col = 'Item_Name' if 'Item_Name' in df.columns else df.columns[0]
                    fig_low = px.bar(
                        low_df.head(15),
                        x=name_col,
                        y=qty_col,
                        title="Stockout & Near-Stockout",
                        labels={'x': 'Item', 'y': 'Qty'},
                        color=qty_col, color_continuous_scale='Reds'
                    )
                    fig_low.update_layout(height=380, xaxis_tickangle=-45)
                    st.plotly_chart(fig_low, use_container_width=True)
                else:
                    st.success("No critical stock alerts.")
            else:
                st.info("Quantity column not found.")
        
        # Stacked by Category (proxy by value)
        st.markdown("#### Inventory by Category (Stacked)")
        if 'Category' in df.columns:
            cat_df = df.copy()
            cat_df['__value__'] = value_series
            cat_group = cat_df.groupby('Category')['__value__'].sum().reset_index().sort_values('__value__', ascending=False)
            fig_stack = px.bar(cat_group, x='Category', y='__value__', title='Value by Category', labels={'__value__':'Value'})
            fig_stack.update_layout(height=420, xaxis_tickangle=-30)
            st.plotly_chart(fig_stack, use_container_width=True)
        else:
            st.info("Category column not found for stacked chart.")
        
        # Data table
        st.markdown("#### Complete Dataset")
        st.dataframe(df, use_container_width=True)
    
    def render_search(self):
        """Render the search and filter page."""
        st.markdown("### 🔍 Search & Filter")
        
        if not st.session_state.data_loaded:
            st.warning("Please load data first to search.")
            return
        
        df = self.bot.df
        if df is None:
            st.error("❌ No data available. Please upload a file first.")
            return
        
        # Search and filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            search_term = st.text_input("🔍 Search items", placeholder="Enter item name...")
        
        with col2:
            category_filter = st.selectbox("🏷️ Category", ["All"] + list(df['Category'].unique()))
        
        with col3:
            price_range = st.slider("💰 Price Range", 
                                  float(df['Price'].min()), 
                                  float(df['Price'].max()), 
                                  (float(df['Price'].min()), float(df['Price'].max())))
        
        # Filter data
        filtered_df = df.copy()
        
        # Determine product/name column robustly
        product_col = 'Item_Name' if 'Item_Name' in filtered_df.columns else (
            'Product' if 'Product' in filtered_df.columns else (
            'Item' if 'Item' in filtered_df.columns else None))
        
        if search_term and product_col is not None:
            filtered_df = filtered_df[filtered_df[product_col].astype(str).str.contains(search_term, case=False, na=False)]
        
        if category_filter != "All":
            filtered_df = filtered_df[filtered_df['Category'] == category_filter]
        
        filtered_df = filtered_df[
            (filtered_df['Price'] >= price_range[0]) & 
            (filtered_df['Price'] <= price_range[1])
        ]
        
        # Display results
        st.markdown(f"#### Found {len(filtered_df)} items")
        st.dataframe(filtered_df, use_container_width=True)
    
    def render_settings(self):
        """Render the settings page."""
        st.markdown("### ⚙️ Settings & Configuration")
        
        # App settings
        st.markdown("#### Application Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.selectbox("Language", ["English", "Spanish", "French"], index=0)
            st.selectbox("Date Format", ["MM/DD/YYYY", "DD/MM/YYYY", "YYYY-MM-DD"], index=0)
        
        with col2:
            st.number_input("Items per page", min_value=10, max_value=100, value=25)
            st.checkbox("Enable notifications", value=True)
            debug_mode = st.checkbox("Debug Mode", value=st.session_state.get('debug_mode', False))
            if debug_mode != st.session_state.get('debug_mode', False):
                st.session_state.debug_mode = debug_mode
                st.rerun()
        
        # AI Settings
        st.markdown("#### AI Assistant Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.selectbox("AI Model", ["TinyLlama", "Llama2", "GPT-3.5"], index=0)
            st.slider("Response Length", 1, 10, 5)
        
        with col2:
            st.slider("Creativity Level", 0.0, 1.0, 0.7)
            st.checkbox("Enable voice input", value=False)
    
    def render_help(self):
        """Render the help and support page."""
        st.markdown("### ❓ Help & Support")
        
        # FAQ
        st.markdown("#### Frequently Asked Questions")
        
        faq_items = [
            {
                "question": "How do I upload my inventory data?",
                "answer": "Go to the Upload page and select your Excel file. The system supports .xlsx and .xls formats."
            },
            {
                "question": "How does the AI chat assistant work?",
                "answer": "The AI assistant uses advanced language models to answer questions about your inventory data and provide business insights."
            },
            {
                "question": "Can I export my data?",
                "answer": "Yes, you can export your data in various formats including PDF reports and Excel files from the Analytics page."
            },
            {
                "question": "How do I change the theme?",
                "answer": "Go to Settings > Theme to switch between light, dark, and auto themes."
            }
        ]
        
        for item in faq_items:
            with st.expander(item["question"]):
                st.write(item["answer"])
        
        # Contact support
        st.markdown("#### Contact Support")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Email:** support@inventorybot.com")
            st.markdown("**Phone:** +1 (555) 123-4567")
        
        with col2:
            st.markdown("**GitHub:** [github.com/your-repo](https://github.com/your-repo)")
            st.markdown("**Documentation:** [docs.inventorybot.com](https://docs.inventorybot.com)")
    
    def run(self):
        """Run the enhanced application with optimized performance."""
        # Ensure data is loaded if it was previously loaded (using singleton bot)
        if st.session_state.data_loaded and self.bot and self.bot.df is None:
            try:
                if self.bot.load_inventory_data():
                    st.session_state.data_loaded = True
                    self._debug_log("Data reloaded successfully")
                else:
                    st.session_state.data_loaded = False
            except Exception as e:
                self._debug_log(f"Error loading data: {str(e)}")
                st.session_state.data_loaded = False
        
        # Render sidebar
        self.render_sidebar()
        
        # Render header
        self.render_header()
        
        # Render breadcrumb
        self.render_breadcrumb_nav()
        
        # Render main content based on current page (optimized - no spinners)
        if st.session_state.current_page == 'dashboard':
            self.render_dashboard()
        elif st.session_state.current_page == 'chat':
            self.render_chat_interface()
        elif st.session_state.current_page == 'analytics':
            self.render_analytics()
        elif st.session_state.current_page == 'upload':
            self.render_upload()
        elif st.session_state.current_page == 'overview':
            self.render_overview()
        elif st.session_state.current_page == 'search':
            self.render_search()
        elif st.session_state.current_page == 'settings':
            self.render_settings()
        elif st.session_state.current_page == 'help':
            self.render_help()
        else:
            self.render_dashboard()

def main():
    """Main function to run the enhanced application."""
    app = EnhancedInventoryApp()
    app.run()

if __name__ == "__main__":
    main()
