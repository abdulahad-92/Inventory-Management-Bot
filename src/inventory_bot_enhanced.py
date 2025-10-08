"""
Enhanced Store Inventory Management Bot
A comprehensive inventory analysis tool with advanced features using Ollama, LangChain, and Streamlit
Designed for Dell Latitude 5320 with CPU-based inference
Enhanced with profit margins, customer segmentation, quality alerts, and more
"""

import pandas as pd
import streamlit as st
import os
import sys
from datetime import datetime, timedelta
import warnings
import re
warnings.filterwarnings('ignore')

# Core libraries
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# LangChain and Ollama
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate

# PDF generation
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch

# Configure Streamlit page
st.set_page_config(
    page_title="Rising Stars Enhanced Inventory Bot",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme and better readability
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #00ff88;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
    }
    .section-header {
        font-size: 1.8rem;
        font-weight: bold;
        color: #ffffff;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #00ff88;
        padding-bottom: 0.5rem;
    }
    .alert-box {
        background-color: #ff4444;
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border-left: 5px solid #ff0000;
    }
    .success-box {
        background-color: #00ff88;
        color: black;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border-left: 5px solid #00cc66;
    }
    .warning-box {
        background-color: #ffaa00;
        color: black;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border-left: 5px solid #ff8800;
    }
    .metric-card {
        background-color: #2d2d2d;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border: 1px solid #444444;
        margin: 0.5rem 0;
    }
    .stTextInput > div > div > input {
        font-size: 1.2rem;
        padding: 0.8rem;
    }
    .stButton > button {
        font-size: 1.1rem;
        padding: 0.8rem 2rem;
        background-color: #00ff88;
        color: black;
        border: none;
        border-radius: 0.5rem;
        font-weight: bold;
    }
    .stButton > button:hover {
        background-color: #00cc66;
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,255,136,0.3);
    }
    .tab-content {
        padding: 1rem 0;
    }
    .help-section {
        background-color: #1a1a1a;
        padding: 2rem;
        border-radius: 0.5rem;
        border: 1px solid #444444;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

class EnhancedInventoryBot:
    def __init__(self):
        self.df = None
        self.vectorstore = None
        self.qa_chain = None
        self.analysis_summary = ""
        self.embeddings = None
        
    def load_inventory_data(self, file_path="data/inventory_realistic.xlsx"):
        """Load inventory data from Excel or CSV file with enhanced column support"""
        try:
            if not os.path.exists(file_path):
                st.error(f"❌ File '{file_path}' not found. Please ensure the file exists in the current directory.")
                return False
            
            # Try to read as Excel first, then CSV if that fails
            try:
                self.df = pd.read_excel(file_path, engine='openpyxl')
            except Exception as e:
                # If Excel fails, try CSV
                if file_path.endswith('.xlsx'):
                    csv_path = file_path.replace('.xlsx', '.csv')
                    if os.path.exists(csv_path):
                        self.df = pd.read_csv(csv_path)
                        st.info(f"📄 Reading from CSV file: {csv_path}")
                    else:
                        # Try reading the .xlsx as CSV
                        self.df = pd.read_csv(file_path)
                        st.info(f"📄 Reading .xlsx file as CSV format")
                else:
                    self.df = pd.read_csv(file_path)
            
            # Define required and optional columns
            required_columns = ['Item_ID', 'Item_Name', 'Category', 'Quantity', 'Price', 
                              'Last_Restock', 'Last_Sale', 'Sales_Last_Week']
            
            optional_columns = ['Supplier', 'Seasonal', 'Promo_Price', 'Expiration_Date',
                              'Cost_Price', 'Returns_Last_Month', 'Customer_Type', 
                              'Shelf_Location', 'Dimensions', 'Min_Stock_Level']
            
            # Check required columns
            missing_columns = [col for col in required_columns if col not in self.df.columns]
            if missing_columns:
                st.error(f"❌ Missing required columns: {missing_columns}")
                st.info("Required columns: Item_ID, Item_Name, Category, Quantity, Price, Last_Restock, Last_Sale, Sales_Last_Week")
                return False
            
            # Add missing optional columns with defaults
            for col in optional_columns:
                if col not in self.df.columns:
                    if col == 'Cost_Price':
                        self.df[col] = self.df['Price'] * 0.7  # Default 70% of price
                    elif col == 'Returns_Last_Month':
                        self.df[col] = 0  # Default no returns
                    elif col == 'Customer_Type':
                        self.df[col] = 'General'  # Default customer type
                    elif col == 'Shelf_Location':
                        self.df[col] = 'Unknown'  # Default location
                    elif col == 'Dimensions':
                        self.df[col] = '0x0x0 inches'  # Default dimensions
                    elif col == 'Min_Stock_Level':
                        self.df[col] = 5  # Default minimum stock level
                    else:
                        self.df[col] = ''  # Default empty string
            
            # Convert date columns
            self.df['Last_Restock'] = pd.to_datetime(self.df['Last_Restock'], errors='coerce')
            self.df['Last_Sale'] = pd.to_datetime(self.df['Last_Sale'], errors='coerce')
            self.df['Expiration_Date'] = pd.to_datetime(self.df['Expiration_Date'], errors='coerce')
            
            # Convert numeric columns
            numeric_columns = ['Quantity', 'Price', 'Cost_Price', 'Sales_Last_Week', 
                             'Returns_Last_Month', 'Min_Stock_Level', 'Promo_Price']
            for col in numeric_columns:
                if col in self.df.columns:
                    self.df[col] = pd.to_numeric(self.df[col], errors='coerce').fillna(0)
            
            st.success(f"✅ Successfully loaded {len(self.df)} items from inventory")
            return True
            
        except Exception as e:
            st.error(f"❌ Error loading inventory data: {str(e)}")
            return False
    
    def calculate_profit_margins(self):
        """Calculate profit margins for all items"""
        if 'Cost_Price' not in self.df.columns or 'Price' not in self.df.columns:
            return pd.DataFrame()
        
        # Calculate profit margin: ((Price - Cost_Price) / Price) * 100
        self.df['Profit_Margin'] = ((self.df['Price'] - self.df['Cost_Price']) / self.df['Price'] * 100).round(2)
        
        # Filter low margin items (< 20%)
        low_margin_items = self.df[self.df['Profit_Margin'] < 20].copy()
        return low_margin_items
    
    def get_custom_stock_alerts(self):
        """Get custom stock alerts based on Min_Stock_Level"""
        if 'Min_Stock_Level' not in self.df.columns:
            return pd.DataFrame()
        
        # Flag items where Quantity < Min_Stock_Level
        custom_alerts = self.df[self.df['Quantity'] < self.df['Min_Stock_Level']].copy()
        return custom_alerts
    
    def get_customer_insights(self):
        """Get customer segmentation insights"""
        if 'Customer_Type' not in self.df.columns or 'Sales_Last_Week' not in self.df.columns:
            return pd.DataFrame()
        
        # Group by Customer_Type and get top 3 items by Sales_Last_Week
        customer_insights = []
        for customer_type in self.df['Customer_Type'].unique():
            if pd.isna(customer_type) or customer_type == '':
                continue
            type_data = self.df[self.df['Customer_Type'] == customer_type]
            top_items = type_data.nlargest(3, 'Sales_Last_Week')[['Item_Name', 'Sales_Last_Week', 'Category']]
            top_items['Customer_Type'] = customer_type
            customer_insights.append(top_items)
        
        if customer_insights:
            return pd.concat(customer_insights, ignore_index=True)
        return pd.DataFrame()
    
    def get_quality_alerts(self):
        """Get quality alerts for items with high returns"""
        if 'Returns_Last_Month' not in self.df.columns:
            return pd.DataFrame()
        
        # Flag items with Returns_Last_Month > 5
        quality_alerts = self.df[self.df['Returns_Last_Month'] > 5].copy()
        return quality_alerts
    
    def get_expiration_alerts(self):
        """Get expiration alerts and markdown suggestions"""
        if 'Expiration_Date' not in self.df.columns:
            return pd.DataFrame(), pd.DataFrame()
        
        # Filter out items with no expiration date
        items_with_expiration = self.df.dropna(subset=['Expiration_Date'])
        
        if items_with_expiration.empty:
            return pd.DataFrame(), pd.DataFrame()
        
        # Items expiring within 30 days
        thirty_days_from_now = datetime.now() + timedelta(days=30)
        expiring_soon = items_with_expiration[items_with_expiration['Expiration_Date'] <= thirty_days_from_now].copy()
        
        # Items expiring within 7 days (suggest 20% markdown)
        seven_days_from_now = datetime.now() + timedelta(days=7)
        urgent_expiration = items_with_expiration[items_with_expiration['Expiration_Date'] <= seven_days_from_now].copy()
        
        if not urgent_expiration.empty:
            urgent_expiration['Suggested_Markdown_Price'] = (urgent_expiration['Price'] * 0.8).round(2)
        
        return expiring_soon, urgent_expiration
    
    def analyze_shelf_space(self):
        """Analyze shelf space based on dimensions"""
        if 'Dimensions' not in self.df.columns:
            return pd.DataFrame()
        
        def parse_dimensions(dim_str):
            """Parse dimensions string to calculate volume"""
            if pd.isna(dim_str) or dim_str == '':
                return 0
            
            # Extract numbers from string like "14x10x1 inches"
            numbers = re.findall(r'\d+\.?\d*', str(dim_str))
            if len(numbers) >= 3:
                try:
                    length, width, height = float(numbers[0]), float(numbers[1]), float(numbers[2])
                    return length * width * height
                except:
                    return 0
            return 0
        
        # Calculate volume for each item
        self.df['Volume'] = self.df['Dimensions'].apply(parse_dimensions)
        
        # Flag large items (volume > 1000 cubic inches)
        large_items = self.df[self.df['Volume'] > 1000].copy()
        return large_items
    
    def get_profit_optimization_insights(self):
        """Generate profit optimization recommendations"""
        if self.df is None:
            return {}
        
        insights = {}
        
        # Calculate profit margins for all items
        self.df['Profit_Margin'] = ((self.df['Price'] - self.df['Cost_Price']) / self.df['Price'] * 100).round(2)
        self.df['Profit_Per_Unit'] = (self.df['Price'] - self.df['Cost_Price']).round(2)
        self.df['Weekly_Profit'] = (self.df['Profit_Per_Unit'] * self.df['Sales_Last_Week']).round(2)
        
        # Top profit generators
        insights['top_profit_generators'] = self.df.nlargest(5, 'Weekly_Profit')[
            ['Item_Name', 'Category', 'Price', 'Cost_Price', 'Profit_Margin', 'Sales_Last_Week', 'Weekly_Profit']
        ].copy()
        
        # Low margin items that need attention
        insights['low_margin_opportunities'] = self.df[
            (self.df['Profit_Margin'] < 25) & (self.df['Sales_Last_Week'] > 0)
        ].nsmallest(5, 'Profit_Margin')[
            ['Item_Name', 'Category', 'Price', 'Cost_Price', 'Profit_Margin', 'Sales_Last_Week']
        ].copy()
        
        # High volume, low margin items (pricing opportunities)
        insights['pricing_opportunities'] = self.df[
            (self.df['Sales_Last_Week'] > 5) & (self.df['Profit_Margin'] < 30)
        ].nsmallest(5, 'Profit_Margin')[
            ['Item_Name', 'Category', 'Price', 'Cost_Price', 'Profit_Margin', 'Sales_Last_Week']
        ].copy()
        
        # Category profit analysis
        category_profit = self.df.groupby('Category').agg({
            'Weekly_Profit': 'sum',
            'Profit_Margin': 'mean',
            'Sales_Last_Week': 'sum'
        }).round(2).sort_values('Weekly_Profit', ascending=False)
        insights['category_profit_analysis'] = category_profit
        
        return insights
    
    def get_purchasing_priorities(self):
        """Generate purchasing priority recommendations"""
        if self.df is None:
            return {}
        
        priorities = {}
        
        # Calculate key metrics
        self.df['Stock_Turnover'] = (self.df['Sales_Last_Week'] / self.df['Quantity']).round(2)
        self.df['ROI'] = ((self.df['Price'] - self.df['Cost_Price']) / self.df['Cost_Price'] * 100).round(2)
        self.df['Demand_Score'] = (self.df['Sales_Last_Week'] * 0.4 + self.df['Stock_Turnover'] * 0.3 + 
                                 (100 - self.df['Quantity']) * 0.3).round(2)
        
        # High priority items (low stock, high demand, good margins)
        high_priority = self.df[
            (self.df['Quantity'] < 10) & 
            (self.df['Sales_Last_Week'] > 2) & 
            (self.df['ROI'] > 20)
        ].nlargest(10, 'Demand_Score')[
            ['Item_Name', 'Category', 'Quantity', 'Sales_Last_Week', 'ROI', 'Demand_Score', 'Supplier']
        ].copy()
        priorities['high_priority'] = high_priority
        
        # Restock recommendations
        restock_needed = self.df[
            (self.df['Quantity'] < self.df['Min_Stock_Level']) & 
            (self.df['Sales_Last_Week'] > 0)
        ].nlargest(10, 'Sales_Last_Week')[
            ['Item_Name', 'Category', 'Quantity', 'Min_Stock_Level', 'Sales_Last_Week', 'Supplier']
        ].copy()
        priorities['restock_needed'] = restock_needed
        
        # New product opportunities (high margin, growing demand)
        new_opportunities = self.df[
            (self.df['ROI'] > 40) & 
            (self.df['Sales_Last_Week'] > 3) & 
            (self.df['Quantity'] > 5)
        ].nlargest(5, 'ROI')[
            ['Item_Name', 'Category', 'ROI', 'Sales_Last_Week', 'Profit_Margin', 'Supplier']
        ].copy()
        priorities['new_opportunities'] = new_opportunities
        
        # Supplier analysis
        supplier_analysis = self.df.groupby('Supplier').agg({
            'ROI': 'mean',
            'Sales_Last_Week': 'sum',
            'Item_Name': 'count'
        }).round(2).sort_values('ROI', ascending=False)
        supplier_analysis.columns = ['Avg_ROI', 'Total_Sales', 'Item_Count']
        priorities['supplier_analysis'] = supplier_analysis
        
        return priorities
    
    def get_business_intelligence_summary(self):
        """Generate comprehensive business intelligence summary"""
        if self.df is None:
            return ""
        
        # Calculate key metrics
        total_revenue = (self.df['Price'] * self.df['Sales_Last_Week']).sum()
        total_profit = ((self.df['Price'] - self.df['Cost_Price']) * self.df['Sales_Last_Week']).sum()
        avg_margin = ((self.df['Price'] - self.df['Cost_Price']) / self.df['Price'] * 100).mean()
        
        # Top performers
        top_sellers = self.df.nlargest(3, 'Sales_Last_Week')[['Item_Name', 'Category', 'Sales_Last_Week']]
        top_profits = self.df.nlargest(3, 'Weekly_Profit')[['Item_Name', 'Category', 'Weekly_Profit']]
        
        # Alerts
        low_stock_count = len(self.df[self.df['Quantity'] < 5])
        quality_issues = len(self.df[self.df['Returns_Last_Month'] > 5])
        
        summary = f"""
        RISING STARS BUSINESS INTELLIGENCE SUMMARY
        ==========================================
        
        FINANCIAL PERFORMANCE:
        - Weekly Revenue: ${total_revenue:,.2f}
        - Weekly Profit: ${total_profit:,.2f}
        - Average Profit Margin: {avg_margin:.1f}%
        
        TOP PERFORMERS:
        Top Sellers: {', '.join([f"{row['Item_Name']} ({row['Sales_Last_Week']} units)" for _, row in top_sellers.iterrows()])}
        Top Profits: {', '.join([f"{row['Item_Name']} (${row['Weekly_Profit']:.2f})" for _, row in top_profits.iterrows()])}
        
        ALERTS:
        - Low Stock Items: {low_stock_count}
        - Quality Issues: {quality_issues}
        
        RECOMMENDATIONS:
        - Focus on high-margin, high-demand items for restocking
        - Review pricing on low-margin, high-volume items
        - Investigate quality issues with high-return items
        - Consider expanding successful product lines
        """
        
        return summary
    
    def analyze_inventory(self):
        """Perform comprehensive inventory analysis with all enhancements"""
        if self.df is None:
            return None
            
        analysis = {}
        
        # Original analysis
        analysis['low_stock'] = self.df[self.df['Quantity'] < 5].copy()
        analysis['top_sellers'] = self.df.nlargest(2, 'Sales_Last_Week').copy()
        thirty_days_ago = datetime.now() - timedelta(days=30)
        analysis['overdue_restocks'] = self.df[self.df['Last_Restock'] < thirty_days_ago].copy()
        analysis['price_suggestions'] = self.df[self.df['Sales_Last_Week'] < 3].copy()
        analysis['price_suggestions']['Suggested_Price'] = analysis['price_suggestions']['Price'] * 0.9
        
        # Category summary
        analysis['category_summary'] = self.df.groupby('Category').agg({
            'Quantity': 'sum',
            'Sales_Last_Week': 'sum',
            'Price': 'mean'
        }).round(2)
        
        # Sales prediction for next week
        analysis['sales_prediction'] = self.df.copy()
        analysis['sales_prediction']['Predicted_Next_Week'] = (self.df['Sales_Last_Week'] * 1.1).round(1)
        
        # New enhanced analysis
        analysis['low_margin_items'] = self.calculate_profit_margins()
        analysis['custom_stock_alerts'] = self.get_custom_stock_alerts()
        analysis['customer_insights'] = self.get_customer_insights()
        analysis['quality_alerts'] = self.get_quality_alerts()
        analysis['expiration_alerts'], analysis['urgent_expiration'] = self.get_expiration_alerts()
        analysis['large_items'] = self.analyze_shelf_space()
        
        # Business intelligence analysis
        analysis['profit_optimization'] = self.get_profit_optimization_insights()
        analysis['purchasing_priorities'] = self.get_purchasing_priorities()
        analysis['business_summary'] = self.get_business_intelligence_summary()
        
        return analysis
    
    def generate_analysis_summary(self, analysis):
        """Generate comprehensive text summary for vector store"""
        if analysis is None:
            return ""
            
        summary_parts = []
        
        # Original analysis
        if not analysis['low_stock'].empty:
            low_stock_items = analysis['low_stock']['Item_Name'].tolist()
            summary_parts.append(f"Low stock items (less than 5 units): {', '.join(low_stock_items)}")
        
        if not analysis['top_sellers'].empty:
            top_sellers = analysis['top_sellers']['Item_Name'].tolist()
            summary_parts.append(f"Top selling items this week: {', '.join(top_sellers)}")
        
        if not analysis['overdue_restocks'].empty:
            overdue_items = analysis['overdue_restocks']['Item_Name'].tolist()
            summary_parts.append(f"Items needing restock (over 30 days old): {', '.join(overdue_items)}")
        
        if not analysis['price_suggestions'].empty:
            price_items = analysis['price_suggestions']['Item_Name'].tolist()
            summary_parts.append(f"Items suggested for 10% price reduction: {', '.join(price_items)}")
        
        # Enhanced analysis
        if not analysis['low_margin_items'].empty:
            low_margin_items = analysis['low_margin_items']['Item_Name'].tolist()
            summary_parts.append(f"Low profit margin items (less than 20%): {', '.join(low_margin_items)}")
        
        if not analysis['custom_stock_alerts'].empty:
            custom_alerts = analysis['custom_stock_alerts']['Item_Name'].tolist()
            summary_parts.append(f"Custom stock alerts (below minimum level): {', '.join(custom_alerts)}")
        
        if not analysis['quality_alerts'].empty:
            quality_items = analysis['quality_alerts']['Item_Name'].tolist()
            summary_parts.append(f"Quality alert items (high returns): {', '.join(quality_items)}")
        
        if not analysis['expiration_alerts'].empty:
            expiring_items = analysis['expiration_alerts']['Item_Name'].tolist()
            summary_parts.append(f"Items expiring within 30 days: {', '.join(expiring_items)}")
        
        if not analysis['urgent_expiration'].empty:
            urgent_items = analysis['urgent_expiration']['Item_Name'].tolist()
            summary_parts.append(f"Items expiring within 7 days (need 20% markdown): {', '.join(urgent_items)}")
        
        if not analysis['large_items'].empty:
            large_items = analysis['large_items']['Item_Name'].tolist()
            summary_parts.append(f"Large items (over 1000 cubic inches): {', '.join(large_items)}")
        
        # Business intelligence data with detailed information
        if 'profit_optimization' in analysis and analysis['profit_optimization']:
            profit_data = analysis['profit_optimization']
            if not profit_data['top_profit_generators'].empty:
                summary_parts.append("TOP PROFIT GENERATORS:")
                for _, row in profit_data['top_profit_generators'].iterrows():
                    summary_parts.append(f"- {row['Item_Name']} ({row['Category']}): ${row['Weekly_Profit']:.2f} weekly profit, {row['Profit_Margin']:.1f}% margin")
            
            if not profit_data['low_margin_opportunities'].empty:
                summary_parts.append("LOW MARGIN OPPORTUNITIES:")
                for _, row in profit_data['low_margin_opportunities'].iterrows():
                    summary_parts.append(f"- {row['Item_Name']} ({row['Category']}): {row['Profit_Margin']:.1f}% margin, {row['Sales_Last_Week']} sales/week")
        
        if 'purchasing_priorities' in analysis and analysis['purchasing_priorities']:
            priority_data = analysis['purchasing_priorities']
            if not priority_data['high_priority'].empty:
                summary_parts.append("HIGH PRIORITY RESTOCK ITEMS:")
                for _, row in priority_data['high_priority'].iterrows():
                    summary_parts.append(f"- {row['Item_Name']} ({row['Category']}): {row['Quantity']} units, {row['Sales_Last_Week']} sales/week, {row['ROI']:.1f}% ROI")
            
            if not priority_data['restock_needed'].empty:
                summary_parts.append("ITEMS NEEDING IMMEDIATE RESTOCK:")
                for _, row in priority_data['restock_needed'].iterrows():
                    summary_parts.append(f"- {row['Item_Name']} ({row['Category']}): {row['Quantity']}/{row['Min_Stock_Level']} units, {row['Sales_Last_Week']} sales/week")
        
        # Customer insights
        if not analysis['customer_insights'].empty:
            for customer_type in analysis['customer_insights']['Customer_Type'].unique():
                type_items = analysis['customer_insights'][analysis['customer_insights']['Customer_Type'] == customer_type]
                top_items = type_items['Item_Name'].tolist()
                summary_parts.append(f"Top items for {customer_type} customers: {', '.join(top_items)}")
        
        # Category performance with detailed breakdown
        for category, data in analysis['category_summary'].iterrows():
            summary_parts.append(f"{category.upper()} CATEGORY: {data['Quantity']} total units, {data['Sales_Last_Week']} sales this week")
            
            # Add top items in each category
            category_items = self.df[self.df['Category'] == category].nlargest(3, 'Sales_Last_Week')
            if not category_items.empty:
                summary_parts.append(f"  Top {category} items:")
                for _, item in category_items.iterrows():
                    summary_parts.append(f"  - {item['Item_Name']}: {item['Sales_Last_Week']} sales, ${item['Price']:.2f} price")
        
        self.analysis_summary = "\n".join(summary_parts)
        
        # Save to file for vector store
        with open('data/inventory_summary.txt', 'w', encoding='utf-8') as f:
            f.write(self.analysis_summary)
        
        return self.analysis_summary
    
    def setup_vector_store(self):
        """Setup Chroma vector store with HuggingFace embeddings"""
        try:
            if not os.path.exists('data/inventory_summary.txt'):
                st.error("❌ Analysis summary not found. Please run analysis first.")
                return False
            
            # Initialize embeddings
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
            
            # Create vector store
            with open('data/inventory_summary.txt', 'r', encoding='utf-8') as f:
                summary_text = f.read()
            
            # Split text into chunks for better retrieval
            text_chunks = [summary_text[i:i+500] for i in range(0, len(summary_text), 500)]
            
            self.vectorstore = Chroma.from_texts(
                texts=text_chunks,
                embedding=self.embeddings,
                persist_directory="./data/chroma_db"
            )
            
            st.success("✅ Vector store initialized successfully")
            return True
            
        except Exception as e:
            st.error(f"❌ Error setting up vector store: {str(e)}")
            return False
    
    def setup_qa_chain(self):
        """Setup conversational retrieval chain with optimized TinyLlama settings"""
        try:
            if self.vectorstore is None:
                st.error("❌ Vector store not initialized")
                return False
            
            # Initialize Ollama LLM with deterministic, grounded settings
            llm = OllamaLLM(
                model="tinyllama",
                temperature=0.0,
                top_p=0.9,
                num_predict=220,
                timeout=6
            )
            
            # Create memory
            memory = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True,
                output_key="answer"
            )
            
            # Grounded prompt: ONLY answer from the provided context, otherwise say you don't know
            prompt_template = """
You are an inventory business analyst. Answer STRICTLY using the provided inventory context.
If the answer is not directly supported by the context, say: "I don't know based on the current data." Do NOT fabricate.

Context (inventory excerpts):
{context}

User question:
{question}

Instructions:
- Cite item names and numbers exactly as shown in the context.
- Prefer concise bullets. Include concrete quantities, categories, prices when present.
- If relevant, add 1-2 short, practical recommendations.
- If context is insufficient, clearly say you don't know.

Answer:
"""
            
            PROMPT = PromptTemplate(
                template=prompt_template,
                input_variables=["context", "question"]
            )
            
            # Create retrieval chain
            self.qa_chain = ConversationalRetrievalChain.from_llm(
                llm=llm,
                retriever=self.vectorstore.as_retriever(search_kwargs={"k": 5}),
                memory=memory,
                combine_docs_chain_kwargs={"prompt": PROMPT},
                return_source_documents=True
            )
            
            st.success("✅ QA chain initialized successfully")
            return True
            
        except Exception as e:
            st.error(f"❌ Error setting up QA chain: {str(e)}")
            st.info("Make sure Ollama is running with: ollama serve")
            return False
    
    def query_inventory(self, question):
        """Query the inventory using natural language with specific handlers"""
        # Generic/small-talk handling first
        if self._is_general_chat(question):
            return self._general_chat_response(question)

        if self.qa_chain is None:
            # Fall back to simple rule-based responses when LLM is unavailable
            return self._fallback_answer(question)
        
        # Handle specific business intelligence questions directly
        question_lower = question.lower()
        # Deterministic handlers take precedence to ensure factual answers
        if any(k in question_lower for k in ["top selling", "best selling", "bestselling", "top sellers", "most sold"]):
            return self._get_top_selling_items()

        if "top-selling electronics" in question_lower or "top selling electronics" in question_lower:
            return self._get_top_selling_electronics()
        elif "how can we earn more profits" in question_lower or "profit optimization" in question_lower:
            return self._get_profit_optimization_advice()
        elif "purchase first priority" in question_lower or "purchasing priority" in question_lower:
            return self._get_purchasing_priorities_advice()
        elif "low margin" in question_lower or "low profit margin" in question_lower or "less than" in question_lower:
            threshold = self._extract_percentage_threshold(question_lower) or 20
            return self._get_low_margin_items(threshold)
        elif "highest profit margins" in question_lower or "profit margins" in question_lower:
            return self._get_highest_profit_margins()
        elif "immediate restocking" in question_lower or "need restocking" in question_lower or "restock needed" in question_lower:
            return self._get_restocking_advice()
        elif "low stock" in question_lower:
            return self._get_low_stock_alerts()
        elif "expiring soon" in question_lower or "expiration" in question_lower:
            days = self._extract_days_threshold(question_lower) or 30
            return self._get_items_expiring_soon(days)
        elif "quality issues" in question_lower or "high return" in question_lower or "quality alerts" in question_lower:
            return self._get_quality_issues()
        elif "top profit" in question_lower:
            return self._get_top_profit_generators()
        elif "pricing opportunities" in question_lower or "price optimization" in question_lower:
            return self._get_pricing_opportunities()
        elif "category performance" in question_lower or "category summary" in question_lower:
            return self._get_category_performance_summary()
        elif "supplier analysis" in question_lower or "best suppliers" in question_lower:
            return self._get_supplier_analysis()
        else:
            # Use AI for other questions
            try:
                result = self.qa_chain({"question": question})
                return result["answer"]
            except Exception as e:
                # Try general chat as a secondary fallback
                try:
                    return self._general_chat_response(question)
                except Exception:
                    return f"❌ Error processing query: {str(e)}"

    def _get_top_selling_items(self):
        """Compute top selling items from available sales signals="""
        if self.df is None or self.df.empty:
            return "No data loaded. Please upload inventory data first."
        product_col = 'Item_Name' if 'Item_Name' in self.df.columns else ('Product' if 'Product' in self.df.columns else ('Item' if 'Item' in self.df.columns else None))
        if product_col is None:
            return "Item name column not found. Expected one of: Item_Name, Product, Item."
        # Preferred sales columns
        sales_cols = [c for c in ['Units_Sold','units_sold','Quantity_Sold','quantity_sold','Sales','sales'] if c in self.df.columns]
        metric_col = None
        if sales_cols:
            metric_col = sales_cols[0]
        elif 'Quantity' in self.df.columns:
            metric_col = 'Quantity'
        elif 'Price' in self.df.columns:
            metric_col = 'Price'
        else:
            return "Sales metrics not found in data to determine top sellers."
        data = self.df[[product_col, metric_col]].dropna()
        data = data.groupby(product_col, as_index=False)[metric_col].sum().sort_values(metric_col, ascending=False).head(5)
        lines = ["🏆 Top Selling Items:"]
        for _, row in data.iterrows():
            val = row[metric_col]
            try:
                val_fmt = f"{val:,.0f}" if isinstance(val, (int,float)) else str(val)
            except Exception:
                val_fmt = str(val)
            lines.append(f"- {row[product_col]} — {metric_col}: {val_fmt}")
        return "\n".join(lines)

    def _is_general_chat(self, text):
        """Detect small talk or generic questions not tied to inventory data"""
        t = text.lower().strip()
        greetings = ["hi", "hello", "hey", "good morning", "good afternoon", "good evening"]
        pleasantries = ["how are you", "thank you", "thanks", "who are you", "what can you do", "help", "about you"]
        generic = ["tell me a joke", "motivate me", "tip", "suggestion", "what is rising stars", "rising stars"]
        triggers = greetings + pleasantries + generic
        if any(t.startswith(g) for g in greetings):
            return True
        return any(k in t for k in pleasantries + generic)

    def _general_chat_response(self, text):
        """Provide a concise, friendly response for general conversation"""
        t = text.lower().strip()
        # Quick rule-based replies for common small talk
        if any(t.startswith(g) for g in ["hi", "hello", "hey"]):
            return "🌟 Hi! I'm the Rising Stars inventory assistant. How can I help today?"
        if "how are you" in t:
            return "I'm running great and ready to analyze your inventory!"
        if "thank" in t:
            return "You're welcome!"
        if "what can you do" in t or "help" in t:
            return (
                "I can analyze inventory, flag low stock, find low margins, forecast, suggest pricing, and answer business questions."
            )
        if "what is rising stars" in t or "rising stars" in t:
            return "Rising Stars is your store's smart analytics assistant for fast, actionable insights."

        # If Ollama is available, generate a short helpful reply
        try:
            llm = OllamaLLM(model="tinyllama", temperature=0.3, top_p=0.9, num_predict=80, timeout=3)
            system_hint = (
                "You are 'Rising Stars' assistant. Be concise, friendly, and helpful. If the question is business-analytics related,"
                " guide the user toward analyzing inventory, but do not fabricate data."
            )
            prompt = f"{system_hint}\n\nUser: {text}\nAssistant:"
            return llm.invoke(prompt)
        except Exception:
            # Last resort generic reply
            return "I'm here to help with your store analytics and general questions. What would you like to do?"

    def _extract_percentage_threshold(self, text):
        """Extract percentage like '15%' from text; return int or None"""
        try:
            import re
            match = re.search(r"(\d{1,3})\s*%", text)
            if match:
                value = int(match.group(1))
                if 0 < value <= 100:
                    return value
        except Exception:
            pass
        return None

    def _extract_days_threshold(self, text):
        """Extract days like 'within 7 days' from text; return int or None"""
        try:
            import re
            match = re.search(r"(\d{1,3})\s*days", text)
            if match:
                return int(match.group(1))
        except Exception:
            pass
        return None

    def _fallback_answer(self, question):
        """Provide simple, deterministic answers if LLM is unavailable"""
        q = question.lower()
        if "low margin" in q:
            threshold = self._extract_percentage_threshold(q) or 20
            return self._get_low_margin_items(threshold)
        if "low stock" in q:
            return self._get_low_stock_alerts()
        if "restock" in q:
            return self._get_restocking_advice()
        if "expire" in q:
            days = self._extract_days_threshold(q) or 30
            return self._get_items_expiring_soon(days)
        if "quality" in q or "return" in q:
            return self._get_quality_issues()
        return "❌ AI assistant not available. Please check Ollama connection."
    
    def _get_top_selling_electronics(self):
        """Get top-selling electronics items"""
        if self.df is None:
            return "❌ No inventory data available"
        
        electronics = self.df[self.df['Category'] == 'Electronics'].nlargest(5, 'Sales_Last_Week')
        
        if electronics.empty:
            return "❌ No electronics items found in inventory"
        
        response = "📱 **Top-Selling Electronics:**\n\n"
        for i, (_, row) in enumerate(electronics.iterrows(), 1):
            response += f"{i}. **{row['Item_Name']}**\n"
            response += f"   - Sales this week: {row['Sales_Last_Week']} units\n"
            response += f"   - Price: ${row['Price']:.2f}\n"
            response += f"   - Stock: {row['Quantity']} units\n"
            response += f"   - Weekly profit: ${(row['Price'] - row['Cost_Price']) * row['Sales_Last_Week']:.2f}\n\n"
        
        return response
    
    def _get_profit_optimization_advice(self):
        """Get profit optimization advice"""
        if self.df is None:
            return "❌ No inventory data available"
        
        # Calculate profit metrics
        self.df['Weekly_Profit'] = (self.df['Price'] - self.df['Cost_Price']) * self.df['Sales_Last_Week']
        self.df['Profit_Margin'] = ((self.df['Price'] - self.df['Cost_Price']) / self.df['Price'] * 100).round(1)
        
        # Top profit generators
        top_profits = self.df.nlargest(3, 'Weekly_Profit')
        
        # Low margin opportunities
        low_margin = self.df[(self.df['Profit_Margin'] < 25) & (self.df['Sales_Last_Week'] > 0)].nsmallest(3, 'Profit_Margin')
        
        response = "💰 **Profit Optimization Strategy:**\n\n"
        
        response += "**🎯 Focus on High-Profit Items:**\n"
        for i, (_, row) in enumerate(top_profits.iterrows(), 1):
            response += f"{i}. **{row['Item_Name']}** - ${row['Weekly_Profit']:.2f} weekly profit ({row['Profit_Margin']:.1f}% margin)\n"
        
        response += "\n**📈 Pricing Opportunities:**\n"
        if not low_margin.empty:
            for i, (_, row) in enumerate(low_margin.iterrows(), 1):
                response += f"{i}. **{row['Item_Name']}** - Only {row['Profit_Margin']:.1f}% margin (${row['Sales_Last_Week']} sales/week)\n"
                response += f"   💡 Consider increasing price by 10-15% to improve margin\n"
        else:
            response += "✅ All items have good profit margins (>25%)\n"
        
        response += "\n**🚀 Action Plan:**\n"
        response += "1. Increase stock of high-profit items\n"
        response += "2. Review pricing on low-margin items\n"
        response += "3. Focus marketing on top performers\n"
        response += "4. Consider discontinuing low-margin, low-sales items\n"
        
        return response
    
    def _get_purchasing_priorities_advice(self):
        """Get purchasing priorities advice"""
        if self.df is None:
            return "❌ No inventory data available"
        
        # Calculate metrics
        self.df['ROI'] = ((self.df['Price'] - self.df['Cost_Price']) / self.df['Cost_Price'] * 100).round(1)
        self.df['Demand_Score'] = (self.df['Sales_Last_Week'] * 0.4 + (100 - self.df['Quantity']) * 0.3 + self.df['ROI'] * 0.3).round(1)
        
        # High priority items
        high_priority = self.df[
            (self.df['Quantity'] < 10) & 
            (self.df['Sales_Last_Week'] > 2) & 
            (self.df['ROI'] > 20)
        ].nlargest(5, 'Demand_Score')
        
        # Restock needed
        restock_needed = self.df[
            (self.df['Quantity'] < self.df['Min_Stock_Level']) & 
            (self.df['Sales_Last_Week'] > 0)
        ].nlargest(5, 'Sales_Last_Week')
        
        response = "🛒 **Purchasing Priority Recommendations:**\n\n"
        
        response += "**🚨 HIGH PRIORITY (Purchase First):**\n"
        if not high_priority.empty:
            for i, (_, row) in enumerate(high_priority.iterrows(), 1):
                response += f"{i}. **{row['Item_Name']}** ({row['Category']})\n"
                response += f"   - Current stock: {row['Quantity']} units\n"
                response += f"   - Sales/week: {row['Sales_Last_Week']}\n"
                response += f"   - ROI: {row['ROI']:.1f}%\n"
                response += f"   - Demand score: {row['Demand_Score']:.1f}\n\n"
        else:
            response += "✅ No high priority items identified\n\n"
        
        response += "**📦 IMMEDIATE RESTOCK NEEDED:**\n"
        if not restock_needed.empty:
            for i, (_, row) in enumerate(restock_needed.iterrows(), 1):
                response += f"{i}. **{row['Item_Name']}** ({row['Category']})\n"
                response += f"   - Stock: {row['Quantity']}/{row['Min_Stock_Level']} units\n"
                response += f"   - Sales/week: {row['Sales_Last_Week']}\n"
                response += f"   - Supplier: {row.get('Supplier', 'Unknown')}\n\n"
        else:
            response += "✅ No immediate restock needed\n\n"
        
        response += "**💡 Purchasing Strategy:**\n"
        response += "1. Order high-priority items first (best ROI + demand)\n"
        response += "2. Restock items below minimum levels immediately\n"
        response += "3. Focus on suppliers with better performance\n"
        response += "4. Consider bulk discounts for high-volume items\n"
        
        return response
    
    def _get_highest_profit_margins(self):
        """Get items with highest profit margins"""
        if self.df is None:
            return "❌ No inventory data available"
        
        self.df['Profit_Margin'] = ((self.df['Price'] - self.df['Cost_Price']) / self.df['Price'] * 100).round(1)
        high_margin = self.df.nlargest(5, 'Profit_Margin')
        
        response = "💰 **Highest Profit Margin Items:**\n\n"
        for i, (_, row) in enumerate(high_margin.iterrows(), 1):
            response += f"{i}. **{row['Item_Name']}** ({row['Category']})\n"
            response += f"   - Profit margin: {row['Profit_Margin']:.1f}%\n"
            response += f"   - Price: ${row['Price']:.2f} | Cost: ${row['Cost_Price']:.2f}\n"
            response += f"   - Sales/week: {row['Sales_Last_Week']} units\n"
            response += f"   - Weekly profit: ${(row['Price'] - row['Cost_Price']) * row['Sales_Last_Week']:.2f}\n\n"
        
        return response
    
    def _get_restocking_advice(self):
        """Get restocking advice"""
        if self.df is None:
            return "❌ No inventory data available"
        
        # Items below minimum stock level
        restock_needed = self.df[
            (self.df['Quantity'] < self.df['Min_Stock_Level']) & 
            (self.df['Sales_Last_Week'] > 0)
        ].nlargest(10, 'Sales_Last_Week')
        
        # Low stock items
        low_stock = self.df[self.df['Quantity'] < 5].nlargest(10, 'Sales_Last_Week')
        
        response = "📦 **Restocking Recommendations:**\n\n"
        
        response += "**🚨 IMMEDIATE RESTOCK (Below Minimum Level):**\n"
        if not restock_needed.empty:
            for i, (_, row) in enumerate(restock_needed.iterrows(), 1):
                response += f"{i}. **{row['Item_Name']}** ({row['Category']})\n"
                response += f"   - Current: {row['Quantity']} units | Minimum: {row['Min_Stock_Level']} units\n"
                response += f"   - Sales/week: {row['Sales_Last_Week']}\n"
                response += f"   - Supplier: {row.get('Supplier', 'Unknown')}\n"
                response += f"   - Suggested order: {max(row['Min_Stock_Level'] * 2, 20)} units\n\n"
        else:
            response += "✅ No items below minimum stock level\n\n"
        
        response += "**⚠️ LOW STOCK ALERT (< 5 units):**\n"
        if not low_stock.empty:
            for i, (_, row) in enumerate(low_stock.iterrows(), 1):
                response += f"{i}. **{row['Item_Name']}** ({row['Category']}) - {row['Quantity']} units left\n"
        else:
            response += "✅ No low stock items\n\n"
        
        response += "**📋 Action Plan:**\n"
        response += "1. Order immediate restock items first\n"
        response += "2. Monitor low stock items closely\n"
        response += "3. Set up automatic reorder points\n"
        response += "4. Consider safety stock for high-demand items\n"
        
        return response

    def _get_low_margin_items(self, threshold=20):
        """List items with profit margin below given threshold (default 20%)"""
        if self.df is None:
            return "❌ No inventory data available"

        low_margin_df = self.calculate_profit_margins()
        if low_margin_df.empty:
            return f"✅ No low-margin items found (all ≥ {threshold}%)"

        # If custom threshold provided, recalc Profit_Margin already exists
        filtered = low_margin_df[low_margin_df['Profit_Margin'] < threshold].copy()
        if filtered.empty:
            return f"✅ No items below {threshold}% margin"

        response = f"⚠️ Low Margin Items (margin < {threshold}%):\n\n"
        for i, (_, row) in enumerate(filtered.nlargest(10, 'Sales_Last_Week').iterrows(), 1):
            response += f"{i}. **{row['Item_Name']}** ({row['Category']})\n"
            response += f"   - Margin: {row['Profit_Margin']:.1f}%\n"
            response += f"   - Price: ${row['Price']:.2f} | Cost: ${row['Cost_Price']:.2f}\n"
            response += f"   - Sales/week: {row['Sales_Last_Week']} | Stock: {row['Quantity']}\n\n"

        return response

    def _get_low_stock_alerts(self):
        """List low stock items (< 5 units)"""
        if self.df is None:
            return "❌ No inventory data available"
        low_stock = self.df[self.df['Quantity'] < 5].nlargest(10, 'Sales_Last_Week')
        if low_stock.empty:
            return "✅ No low stock items (<5 units)"
        resp = "⚠️ Low Stock Items (< 5 units):\n\n"
        for i, (_, row) in enumerate(low_stock.iterrows(), 1):
            resp += f"{i}. **{row['Item_Name']}** ({row['Category']}) - {row['Quantity']} units left\n"
        return resp

    def _get_items_expiring_soon(self, days=30):
        """List items with expiration within N days"""
        if self.df is None or 'Expiration_Date' not in self.df.columns:
            return "❌ No expiration data available"
        df_exp = self.df.dropna(subset=['Expiration_Date']).copy()
        if df_exp.empty:
            return "✅ No items with expiration dates"
        cutoff = datetime.now() + timedelta(days=days)
        soon = df_exp[df_exp['Expiration_Date'] <= cutoff].sort_values('Expiration_Date').head(15)
        if soon.empty:
            return f"✅ No items expiring within {days} days"
        resp = f"⏰ Items expiring within {days} days:\n\n"
        for i, (_, row) in enumerate(soon.iterrows(), 1):
            days_left = (row['Expiration_Date'] - datetime.now()).days
            resp += f"{i}. **{row['Item_Name']}** ({row['Category']}) - {max(days_left,0)} days left\n"
        return resp

    def _get_quality_issues(self):
        """Items with high returns (Returns_Last_Month > 5)"""
        if self.df is None or 'Returns_Last_Month' not in self.df.columns:
            return "❌ No quality/returns data available"
        issues = self.df[self.df['Returns_Last_Month'] > 5].nlargest(10, 'Returns_Last_Month')
        if issues.empty:
            return "✅ No quality issues detected"
        resp = "🔍 Quality Alerts (more than 5 returns last month):\n\n"
        for i, (_, row) in enumerate(issues.iterrows(), 1):
            resp += f"{i}. **{row['Item_Name']}** ({row['Category']}) - {row['Returns_Last_Month']} returns\n"
        return resp

    def _get_top_profit_generators(self):
        """Top items by weekly profit"""
        if self.df is None:
            return "❌ No inventory data available"
        df = self.df.copy()
        df['Weekly_Profit'] = (df['Price'] - df['Cost_Price']) * df['Sales_Last_Week']
        top = df.nlargest(5, 'Weekly_Profit')
        if top.empty:
            return "No profit data available"
        resp = "💰 Top Profit Generators:\n\n"
        for i, (_, row) in enumerate(top.iterrows(), 1):
            resp += f"{i}. **{row['Item_Name']}** - ${row['Weekly_Profit']:.2f}/week ({row['Profit_Margin'] if 'Profit_Margin' in row else ((row['Price']-row['Cost_Price'])/row['Price']*100):.1f}% margin)\n"
        return resp

    def _get_pricing_opportunities(self):
        """High volume, low margin items"""
        if self.df is None:
            return "❌ No inventory data available"
        df = self.df.copy()
        df['Profit_Margin'] = ((df['Price'] - df['Cost_Price']) / df['Price'] * 100).round(1)
        opp = df[(df['Sales_Last_Week'] > 5) & (df['Profit_Margin'] < 30)].nsmallest(5, 'Profit_Margin')
        if opp.empty:
            return "No pricing opportunities identified"
        resp = "💡 Pricing Opportunities (high volume, low margin):\n\n"
        for i, (_, row) in enumerate(opp.iterrows(), 1):
            resp += f"{i}. **{row['Item_Name']}** - {row['Sales_Last_Week']} sales/week, {row['Profit_Margin']:.1f}% margin\n"
        return resp

    def _get_category_performance_summary(self):
        """Summarize sales by category"""
        if self.df is None:
            return "❌ No inventory data available"
        summary = self.df.groupby('Category').agg({
            'Sales_Last_Week': 'sum',
            'Quantity': 'sum'
        }).sort_values('Sales_Last_Week', ascending=False)
        lines = ["📊 Category Performance:"]
        for category, row in summary.iterrows():
            lines.append(f"- {category}: {int(row['Sales_Last_Week'])} sales/week, {int(row['Quantity'])} total units")
        return "\n".join(lines)

    def _get_supplier_analysis(self):
        """Basic supplier performance summary"""
        if self.df is None or 'Supplier' not in self.df.columns:
            return "❌ No supplier data available"
        df = self.df.copy()
        df['Weekly_Profit'] = (df['Price'] - df['Cost_Price']) * df['Sales_Last_Week']
        sup = df.groupby('Supplier').agg({
            'Weekly_Profit': 'sum',
            'Sales_Last_Week': 'sum',
            'Item_ID': 'count'
        }).rename(columns={'Item_ID': 'Item_Count'}).sort_values('Weekly_Profit', ascending=False).head(5)
        lines = ["🏭 Supplier Analysis (top 5 by weekly profit):"]
        for supplier, row in sup.iterrows():
            lines.append(f"- {supplier}: ${row['Weekly_Profit']:.2f}/week profit, {int(row['Sales_Last_Week'])} sales, {int(row['Item_Count'])} items")
        return "\n".join(lines)
    
    def generate_pdf_report(self, analysis):
        """Generate comprehensive PDF report of inventory analysis"""
        try:
            filename = "enhanced_inventory_report.pdf"
            doc = SimpleDocTemplate(filename, pagesize=letter)
            styles = getSampleStyleSheet()
            story = []
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=30,
                textColor=colors.HexColor('#00ff88')
            )
            story.append(Paragraph("Rising Stars Enhanced Inventory Report", title_style))
            story.append(Spacer(1, 20))
            
            # Report date
            story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Enhanced sections
            sections = [
                ("Low Stock Items", analysis['low_stock'], ['Item_Name', 'Category', 'Quantity', 'Price']),
                ("Custom Stock Alerts", analysis['custom_stock_alerts'], ['Item_Name', 'Category', 'Quantity', 'Min_Stock_Level']),
                ("Low Margin Items", analysis['low_margin_items'], ['Item_Name', 'Category', 'Price', 'Cost_Price', 'Profit_Margin']),
                ("Quality Alerts", analysis['quality_alerts'], ['Item_Name', 'Category', 'Returns_Last_Month']),
                ("Expiration Alerts", analysis['expiration_alerts'], ['Item_Name', 'Category', 'Expiration_Date']),
                ("Large Items", analysis['large_items'], ['Item_Name', 'Category', 'Dimensions', 'Volume'])
            ]
            
            for section_name, data, columns in sections:
                if not data.empty:
                    story.append(Paragraph(section_name, styles['Heading2']))
                    
                    # Prepare table data
                    table_data = [columns]
                    for _, row in data.iterrows():
                        row_data = []
                        for col in columns:
                            if col in data.columns:
                                if col == 'Profit_Margin':
                                    row_data.append(f"{row[col]:.1f}%")
                                elif col == 'Volume':
                                    row_data.append(f"{row[col]:.0f} in³")
                                else:
                                    row_data.append(str(row[col]))
                            else:
                                row_data.append("N/A")
                        table_data.append(row_data)
                    
                    # Create table
                    table = Table(table_data)
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00ff88')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 12),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black)
                    ]))
                    story.append(table)
                    story.append(Spacer(1, 20))
            
            doc.build(story)
            return filename
            
        except Exception as e:
            st.error(f"❌ Error generating PDF report: {str(e)}")
            return None

def create_overview_tab(analysis):
    """Create the Overview tab content"""
    st.markdown('<div class="section-header">📊 Inventory Overview</div>', unsafe_allow_html=True)
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Items", len(analysis['sales_prediction']))
    with col2:
        total_quantity = analysis['sales_prediction']['Quantity'].sum()
        st.metric("Total Stock", f"{total_quantity:,}")
    with col3:
        total_sales = analysis['sales_prediction']['Sales_Last_Week'].sum()
        st.metric("Weekly Sales", f"{total_sales:,}")
    with col4:
        avg_price = analysis['sales_prediction']['Price'].mean()
        st.metric("Avg Price", f"${avg_price:.2f}")
    
    # Alerts Section
    st.markdown('<div class="section-header">🚨 Alerts</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if not analysis['low_stock'].empty:
            st.markdown('<div class="alert-box">', unsafe_allow_html=True)
            st.markdown("**⚠️ Low Stock Items**")
            for _, row in analysis['low_stock'].iterrows():
                st.write(f"• {row['Item_Name']} ({row['Category']}): {row['Quantity']} units left")
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="success-box">✅ All items have sufficient stock</div>', unsafe_allow_html=True)
    
    with col2:
        if not analysis['overdue_restocks'].empty:
            st.markdown('<div class="alert-box">', unsafe_allow_html=True)
            st.markdown("**🔄 Overdue Restocks**")
            for _, row in analysis['overdue_restocks'].iterrows():
                days_old = (datetime.now() - row['Last_Restock']).days
                st.write(f"• {row['Item_Name']}: {days_old} days since last restock")
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="success-box">✅ All items recently restocked</div>', unsafe_allow_html=True)
    
    # Charts Section
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="section-header">📈 Sales Chart</div>', unsafe_allow_html=True)
        if not analysis['sales_prediction'].empty:
            fig = px.bar(
                analysis['sales_prediction'], 
                x='Item_Name', 
                y='Sales_Last_Week',
                title="Sales This Week by Item",
                color='Sales_Last_Week',
                color_continuous_scale='Viridis'
            )
            fig.update_layout(
                xaxis_tickangle=-45,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='white'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown('<div class="section-header">📊 Category Performance</div>', unsafe_allow_html=True)
        if not analysis['category_summary'].empty:
            fig = px.pie(
                analysis['category_summary'], 
                values='Sales_Last_Week', 
                names=analysis['category_summary'].index,
                title="Sales Distribution by Category"
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='white'
            )
            st.plotly_chart(fig, use_container_width=True)

def create_analysis_tab(analysis):
    """Create the Analysis tab content"""
    st.markdown('<div class="section-header">📈 Advanced Analysis</div>', unsafe_allow_html=True)
    
    # Profit Margin Analysis
    st.markdown('<div class="section-header">💰 Profit Margin Analysis</div>', unsafe_allow_html=True)
    
    if not analysis['low_margin_items'].empty:
        st.markdown('<div class="warning-box">', unsafe_allow_html=True)
        st.markdown("**⚠️ Low Margin Items (Less than 20%)**")
        for _, row in analysis['low_margin_items'].iterrows():
            st.write(f"• {row['Item_Name']}: {row['Profit_Margin']:.1f}% margin (${row['Price']:.2f} - ${row['Cost_Price']:.2f})")
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="success-box">✅ All items have healthy profit margins</div>', unsafe_allow_html=True)
    
    # Customer Insights
    st.markdown('<div class="section-header">👥 Customer Insights</div>', unsafe_allow_html=True)
    
    if not analysis['customer_insights'].empty:
        for customer_type in analysis['customer_insights']['Customer_Type'].unique():
            type_data = analysis['customer_insights'][analysis['customer_insights']['Customer_Type'] == customer_type]
            st.markdown(f"**{customer_type} Customers:**")
            for _, row in type_data.iterrows():
                st.write(f"• {row['Item_Name']} ({row['Category']}): {row['Sales_Last_Week']} sales")
    else:
        st.info("No customer segmentation data available")
    
    # Shelf Space Analysis
    st.markdown('<div class="section-header">📦 Shelf Space Analysis</div>', unsafe_allow_html=True)
    
    if not analysis['large_items'].empty:
        st.markdown('<div class="warning-box">', unsafe_allow_html=True)
        st.markdown("**📦 Large Items (Over 1000 cubic inches)**")
        for _, row in analysis['large_items'].iterrows():
            st.write(f"• {row['Item_Name']}: {row['Dimensions']} ({row['Volume']:.0f} in³)")
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="success-box">✅ No oversized items detected</div>', unsafe_allow_html=True)

def create_alerts_tab(analysis):
    """Create the Alerts tab content"""
    st.markdown('<div class="section-header">🚨 Enhanced Alerts</div>', unsafe_allow_html=True)
    
    # Custom Stock Alerts
    st.markdown('<div class="section-header">📦 Custom Stock Alerts</div>', unsafe_allow_html=True)
    
    if not analysis['custom_stock_alerts'].empty:
        st.markdown('<div class="alert-box">', unsafe_allow_html=True)
        st.markdown("**⚠️ Items Below Minimum Stock Level**")
        for _, row in analysis['custom_stock_alerts'].iterrows():
            st.write(f"• {row['Item_Name']}: {row['Quantity']} units (min: {row['Min_Stock_Level']})")
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="success-box">✅ All items meet minimum stock requirements</div>', unsafe_allow_html=True)
    
    # Quality Alerts
    st.markdown('<div class="section-header">🔍 Quality Alerts</div>', unsafe_allow_html=True)
    
    if not analysis['quality_alerts'].empty:
        st.markdown('<div class="alert-box">', unsafe_allow_html=True)
        st.markdown("**⚠️ High Return Items (More than 5 returns last month)**")
        for _, row in analysis['quality_alerts'].iterrows():
            st.write(f"• {row['Item_Name']}: {row['Returns_Last_Month']} returns")
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="success-box">✅ No quality issues detected</div>', unsafe_allow_html=True)
    
    # Expiration Alerts
    st.markdown('<div class="section-header">⏰ Expiration Alerts</div>', unsafe_allow_html=True)
    
    if not analysis['expiration_alerts'].empty:
        st.markdown('<div class="warning-box">', unsafe_allow_html=True)
        st.markdown("**⏰ Items Expiring Within 30 Days**")
        for _, row in analysis['expiration_alerts'].iterrows():
            days_left = (row['Expiration_Date'] - datetime.now()).days
            st.write(f"• {row['Item_Name']}: {days_left} days left")
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="success-box">✅ No items expiring soon</div>', unsafe_allow_html=True)
    
    if not analysis['urgent_expiration'].empty:
        st.markdown('<div class="alert-box">', unsafe_allow_html=True)
        st.markdown("**🚨 URGENT: Items Expiring Within 7 Days (20% Markdown Suggested)**")
        for _, row in analysis['urgent_expiration'].iterrows():
            days_left = (row['Expiration_Date'] - datetime.now()).days
            st.write(f"• {row['Item_Name']}: {days_left} days left - Suggested price: ${row['Suggested_Markdown_Price']:.2f}")
        st.markdown('</div>', unsafe_allow_html=True)

def create_ai_queries_tab(bot):
    """Create the AI Queries tab content"""
    st.markdown('<div class="section-header">🤖 AI Assistant</div>', unsafe_allow_html=True)
    
    # Chat input
    user_question = st.text_input(
        "Ask me anything about your inventory:",
        placeholder="e.g., Which items have low margins? Show items expiring soon. What are popular items for families?",
        key="chat_input"
    )
    
    if st.button("Ask AI Assistant", type="primary"):
        if user_question and bot.qa_chain:
            with st.spinner("🤔 Thinking..."):
                response = bot.query_inventory(user_question)
                if 'chat_history' not in st.session_state:
                    st.session_state.chat_history = []
                st.session_state.chat_history.append({"question": user_question, "answer": response})
    
    # Display chat history
    if 'chat_history' in st.session_state and st.session_state.chat_history:
        st.markdown("### 💬 Chat History")
        for i, chat in enumerate(reversed(st.session_state.chat_history[-5:])):  # Show last 5 conversations
            with st.expander(f"Q: {chat['question']}"):
                st.write(chat['answer'])

def create_business_intelligence_tab(analysis):
    """Create the Business Intelligence tab content"""
    st.markdown('<div class="section-header">💡 Business Intelligence Dashboard</div>', unsafe_allow_html=True)
    
    if analysis is None:
        st.warning("⚠️ No analysis data available. Please load inventory data first.")
        return
    
    # Business Summary
    if 'business_summary' in analysis and analysis['business_summary']:
        st.markdown("### 📊 Business Summary")
        st.text(analysis['business_summary'])
        st.markdown("---")
    
    # Profit Optimization
    if 'profit_optimization' in analysis and analysis['profit_optimization']:
        profit_data = analysis['profit_optimization']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 💰 Top Profit Generators")
            if not profit_data['top_profit_generators'].empty:
                st.dataframe(
                    profit_data['top_profit_generators'],
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No profit data available")
        
        with col2:
            st.markdown("#### 📈 Low Margin Opportunities")
            if not profit_data['low_margin_opportunities'].empty:
                st.dataframe(
                    profit_data['low_margin_opportunities'],
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No low margin items found")
        
        # Pricing Opportunities
        st.markdown("#### 💡 Pricing Opportunities")
        if not profit_data['pricing_opportunities'].empty:
            st.dataframe(
                profit_data['pricing_opportunities'],
                use_container_width=True,
                hide_index=True
            )
            st.info("💡 These high-volume, low-margin items could benefit from price optimization")
        else:
            st.info("No pricing opportunities identified")
        
        # Category Profit Analysis
        st.markdown("#### 📊 Category Profit Analysis")
        if not profit_data['category_profit_analysis'].empty:
            st.dataframe(
                profit_data['category_profit_analysis'],
                use_container_width=True
            )
        
        st.markdown("---")
    
    # Purchasing Priorities
    if 'purchasing_priorities' in analysis and analysis['purchasing_priorities']:
        priority_data = analysis['purchasing_priorities']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🚨 High Priority Restock")
            if not priority_data['high_priority'].empty:
                st.dataframe(
                    priority_data['high_priority'],
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No high priority items identified")
        
        with col2:
            st.markdown("#### 📦 Immediate Restock Needed")
            if not priority_data['restock_needed'].empty:
                st.dataframe(
                    priority_data['restock_needed'],
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No immediate restock needed")
        
        # New Opportunities
        st.markdown("#### 🌟 New Product Opportunities")
        if not priority_data['new_opportunities'].empty:
            st.dataframe(
                priority_data['new_opportunities'],
                use_container_width=True,
                hide_index=True
            )
            st.info("💡 These high-margin, high-demand items could be expanded")
        else:
            st.info("No new opportunities identified")
        
        # Supplier Analysis
        st.markdown("#### 🏭 Supplier Analysis")
        if not priority_data['supplier_analysis'].empty:
            st.dataframe(
                priority_data['supplier_analysis'],
                use_container_width=True
            )
            st.info("💡 Focus on suppliers with higher ROI and better performance")
        else:
            st.info("No supplier data available")
        
        st.markdown("---")
    
    # Quick Action Buttons
    st.markdown("### ⚡ Quick Actions")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 Generate Profit Report", type="primary"):
            st.info("💡 Focus on items with highest weekly profit and lowest margins for optimization")
    
    with col2:
        if st.button("🛒 Create Purchase List", type="secondary"):
            st.info("💡 Prioritize high-demand, high-margin items for immediate restocking")
    
    with col3:
        if st.button("💰 Price Optimization", type="secondary"):
            st.info("💡 Review pricing on low-margin, high-volume items for better profitability")

def create_help_section():
    """Create the Help section"""
    st.markdown('<div class="help-section">', unsafe_allow_html=True)
    st.markdown("### 📚 Help & User Guide")
    
    st.markdown("""
    **How to Use the Enhanced Inventory Bot:**
    
    1. **Upload Data**: Use the sidebar to upload your `inventory_realistic.xlsx` file with 18 columns (or place it in the data/ folder)
    2. **Navigate Tabs**: 
       - **Overview**: Summary insights, alerts, and charts
       - **Analysis**: Profit margins, customer insights, shelf space analysis
       - **Alerts**: Custom stock, quality, and expiration alerts
       - **AI Queries**: Ask questions about your inventory
    3. **Generate Reports**: Download comprehensive PDF reports
    4. **Update Data**: Upload new Excel files for real-time analysis
    
    **Key Features:**
    - **Profit Margin Analysis**: Identify low-margin items for pricing optimization
    - **Custom Stock Alerts**: Personalized alerts based on minimum stock levels
    - **Customer Segmentation**: Understand customer preferences by type
    - **Quality Alerts**: Flag items with high return rates
    - **Expiration Tracking**: Prevent waste with expiration date monitoring
    - **Shelf Space Analysis**: Optimize store layout with volume insights
    - **AI Assistant**: Ask natural language questions about your inventory
    
    **Sample Questions:**
    - "Which items have low profit margins?"
    - "Show me items expiring soon"
    - "What are popular items for families?"
    - "Which items need quality review?"
    - "What are my top-selling electronics?"
    """)
    st.markdown('</div>', unsafe_allow_html=True)

def main():
    """Main Streamlit application with enhanced features"""
    
    # Initialize session state
    if 'bot' not in st.session_state:
        st.session_state.bot = EnhancedInventoryBot()
    if 'analysis' not in st.session_state:
        st.session_state.analysis = None
    
    # Header
    st.markdown('<div class="main-header">🌟 Rising Stars Enhanced Inventory Bot 📊</div>', unsafe_allow_html=True)
    
    # Sidebar for file upload and system status
    with st.sidebar:
        st.markdown("### 📁 File Management")
        
        # Add a key to the file uploader to prevent re-processing
        if 'file_upload_key' not in st.session_state:
            st.session_state.file_upload_key = 0
            
        uploaded_file = st.file_uploader(
            "Upload inventory_realistic.xlsx (or place in data/ folder)", 
            type=['xlsx'],
            help="Upload a new inventory file to update the analysis",
            key=f"file_uploader_{st.session_state.file_upload_key}"
        )
        
        if uploaded_file is not None:
            try:
                # Save uploaded file
                with open("data/inventory_realistic.xlsx", "wb") as f:
                    f.write(uploaded_file.getbuffer())
                st.success("✅ File uploaded successfully!")
                
                # Reset analysis and bot
                st.session_state.analysis = None
                st.session_state.bot = EnhancedInventoryBot()
                
                # Force reload by clearing cache
                st.cache_data.clear()
                
                # Show loading message
                with st.spinner("🔄 Processing new inventory data..."):
                    # Load and analyze the new data
                    if st.session_state.bot.load_inventory_data():
                        st.session_state.analysis = st.session_state.bot.analyze_inventory()
                        st.session_state.bot.generate_analysis_summary(st.session_state.analysis)
                        
                        # Setup AI components
                        if st.session_state.bot.setup_vector_store():
                            st.session_state.bot.setup_qa_chain()
                        st.success("✅ New inventory data processed successfully!")
                        
                        # Reset the file uploader to prevent re-processing
                        st.session_state.file_upload_key += 1
                        st.rerun()
                    else:
                        st.error("❌ Failed to process uploaded file")
                
            except Exception as e:
                st.error(f"❌ Error uploading file: {str(e)}")
        
        st.markdown("### 🔧 System Status")
        if os.path.exists('data/inventory_realistic.xlsx'):
            st.success("✅ inventory_realistic.xlsx found in data/ folder")
        else:
            st.error("❌ inventory_realistic.xlsx not found in data/ folder")
        
        # Check Ollama status
        try:
            import subprocess
            result = subprocess.run(['ollama', 'list'], capture_output=True, text=True, timeout=5)
            if 'tinyllama' in result.stdout:
                st.success("✅ Ollama + TinyLlama ready")
            else:
                st.warning("⚠️ Ollama running but TinyLlama not found")
        except:
            st.error("❌ Ollama not running")
            st.info("Run: ollama serve")
        
        # Help section
        create_help_section()
    
    # Main content
    if not os.path.exists('data/inventory_realistic.xlsx'):
        st.error("❌ Please upload an inventory_realistic.xlsx file using the sidebar or place one in the data/ folder.")
        st.info("The file should contain columns: Item_ID, Item_Name, Category, Quantity, Price, Last_Restock, Last_Sale, Sales_Last_Week, Supplier, Seasonal, Promo_Price, Expiration_Date, Cost_Price, Returns_Last_Month, Customer_Type, Shelf_Location, Dimensions, Min_Stock_Level")
        return
    
    # Load and analyze data
    if st.session_state.analysis is None:
        with st.spinner("🔄 Loading and analyzing inventory data..."):
            if st.session_state.bot.load_inventory_data():
                st.session_state.analysis = st.session_state.bot.analyze_inventory()
                st.session_state.bot.generate_analysis_summary(st.session_state.analysis)
                
                # Setup AI components
                if st.session_state.bot.setup_vector_store():
                    st.session_state.bot.setup_qa_chain()
    
    if st.session_state.analysis is None:
        st.error("❌ Failed to load inventory data")
        return
    
    analysis = st.session_state.analysis
    
    # Create tabbed interface
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Overview", "📈 Analysis", "🚨 Alerts", "🤖 AI Queries", "💡 Business Intelligence"])
    
    with tab1:
        create_overview_tab(analysis)
    
    with tab2:
        create_analysis_tab(analysis)
    
    with tab3:
        create_alerts_tab(analysis)
    
    with tab4:
        create_ai_queries_tab(st.session_state.bot)
    
    with tab5:
        create_business_intelligence_tab(analysis)
    
    # PDF Report Generation (at bottom of all tabs)
    st.markdown('<div class="section-header">📄 Generate Enhanced Report</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        if st.button("📊 Generate Enhanced PDF Report", type="secondary"):
            with st.spinner("🔄 Generating enhanced PDF report..."):
                filename = st.session_state.bot.generate_pdf_report(analysis)
                if filename:
                    st.success(f"✅ Enhanced report generated: {filename}")
                    
                    # Provide download link
                    with open(filename, "rb") as pdf_file:
                        st.download_button(
                            label="📥 Download Enhanced Report",
                            data=pdf_file.read(),
                            file_name=filename,
                            mime="application/pdf"
                        )
    
    with col2:
        st.info("💡 The enhanced PDF report includes profit margins, customer insights, quality alerts, expiration tracking, and shelf space analysis.")

if __name__ == "__main__":
    main()
