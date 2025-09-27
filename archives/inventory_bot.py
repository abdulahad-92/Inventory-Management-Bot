"""
Store Inventory Management Bot
A comprehensive inventory analysis tool using Ollama, LangChain, and Streamlit
Designed for Dell Latitude 5320 with CPU-based inference
"""

import pandas as pd
import streamlit as st
import os
import sys
from datetime import datetime, timedelta
import warnings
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
    page_title="Rising Stars Inventory Bot",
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
</style>
""", unsafe_allow_html=True)

class InventoryBot:
    def __init__(self):
        self.df = None
        self.vectorstore = None
        self.qa_chain = None
        self.analysis_summary = ""
        self.embeddings = None
        
    def load_inventory_data(self, file_path="inventory.xlsx"):
        """Load inventory data from Excel or CSV file"""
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
            
            # Validate required columns
            required_columns = ['Item_ID', 'Item_Name', 'Category', 'Quantity', 'Price', 
                              'Last_Restock', 'Last_Sale', 'Sales_Last_Week']
            
            missing_columns = [col for col in required_columns if col not in self.df.columns]
            if missing_columns:
                st.error(f"❌ Missing required columns: {missing_columns}")
                st.info("Required columns: Item_ID, Item_Name, Category, Quantity, Price, Last_Restock, Last_Sale, Sales_Last_Week")
                return False
            
            # Convert date columns
            self.df['Last_Restock'] = pd.to_datetime(self.df['Last_Restock'])
            self.df['Last_Sale'] = pd.to_datetime(self.df['Last_Sale'])
            
            st.success(f"✅ Successfully loaded {len(self.df)} items from inventory")
            return True
            
        except Exception as e:
            st.error(f"❌ Error loading inventory data: {str(e)}")
            return False
    
    def analyze_inventory(self):
        """Perform comprehensive inventory analysis"""
        if self.df is None:
            return None
            
        analysis = {}
        
        # Low stock items (Quantity < 5)
        analysis['low_stock'] = self.df[self.df['Quantity'] < 5].copy()
        
        # Top sellers (top 2 by Sales_Last_Week)
        analysis['top_sellers'] = self.df.nlargest(2, 'Sales_Last_Week').copy()
        
        # Overdue restocks (Last_Restock older than 30 days)
        thirty_days_ago = datetime.now() - timedelta(days=30)
        analysis['overdue_restocks'] = self.df[self.df['Last_Restock'] < thirty_days_ago].copy()
        
        # Price reduction suggestions (Sales_Last_Week < 3)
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
        
        return analysis
    
    def generate_analysis_summary(self, analysis):
        """Generate text summary for vector store"""
        if analysis is None:
            return ""
            
        summary_parts = []
        
        # Low stock summary
        if not analysis['low_stock'].empty:
            low_stock_items = analysis['low_stock']['Item_Name'].tolist()
            summary_parts.append(f"Low stock items (less than 5 units): {', '.join(low_stock_items)}")
        
        # Top sellers summary
        if not analysis['top_sellers'].empty:
            top_sellers = analysis['top_sellers']['Item_Name'].tolist()
            summary_parts.append(f"Top selling items this week: {', '.join(top_sellers)}")
        
        # Overdue restocks summary
        if not analysis['overdue_restocks'].empty:
            overdue_items = analysis['overdue_restocks']['Item_Name'].tolist()
            summary_parts.append(f"Items needing restock (over 30 days old): {', '.join(overdue_items)}")
        
        # Price suggestions summary
        if not analysis['price_suggestions'].empty:
            price_items = analysis['price_suggestions']['Item_Name'].tolist()
            summary_parts.append(f"Items suggested for 10% price reduction: {', '.join(price_items)}")
        
        # Category performance
        for category, data in analysis['category_summary'].iterrows():
            summary_parts.append(f"{category} category: {data['Quantity']} total units, {data['Sales_Last_Week']} sales this week")
        
        self.analysis_summary = "\n".join(summary_parts)
        
        # Save to file for vector store
        with open('inventory_summary.txt', 'w', encoding='utf-8') as f:
            f.write(self.analysis_summary)
        
        return self.analysis_summary
    
    def setup_vector_store(self):
        """Setup Chroma vector store with HuggingFace embeddings"""
        try:
            if not os.path.exists('inventory_summary.txt'):
                st.error("❌ Analysis summary not found. Please run analysis first.")
                return False
            
            # Initialize embeddings
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
            
            # Create vector store
            with open('inventory_summary.txt', 'r', encoding='utf-8') as f:
                summary_text = f.read()
            
            # Split text into chunks for better retrieval
            text_chunks = [summary_text[i:i+500] for i in range(0, len(summary_text), 500)]
            
            self.vectorstore = Chroma.from_texts(
                texts=text_chunks,
                embedding=self.embeddings,
                persist_directory="./chroma_db"
            )
            
            st.success("✅ Vector store initialized successfully")
            return True
            
        except Exception as e:
            st.error(f"❌ Error setting up vector store: {str(e)}")
            return False
    
    def setup_qa_chain(self):
        """Setup conversational retrieval chain with Ollama"""
        try:
            if self.vectorstore is None:
                st.error("❌ Vector store not initialized")
                return False
            
            # Initialize Ollama LLM
            llm = OllamaLLM(
                model="tinyllama",
                temperature=0.1,
                top_p=0.9
            )
            
            # Create memory
            memory = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True,
                output_key="answer"
            )
            
            # Custom prompt template
            prompt_template = """
            You are a helpful inventory management assistant for Rising Stars store. 
            Use the following context to answer questions about inventory, sales, and stock management.
            
            Context: {context}
            
            Question: {question}
            
            Provide clear, concise answers based on the inventory data. If you don't know something, say so.
            Focus on actionable insights for store management.
            
            Answer:"""
            
            PROMPT = PromptTemplate(
                template=prompt_template,
                input_variables=["context", "question"]
            )
            
            # Create retrieval chain
            self.qa_chain = ConversationalRetrievalChain.from_llm(
                llm=llm,
                retriever=self.vectorstore.as_retriever(search_kwargs={"k": 3}),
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
        """Query the inventory using natural language"""
        if self.qa_chain is None:
            return "QA chain not initialized. Please check Ollama connection."
        
        try:
            result = self.qa_chain({"question": question})
            return result["answer"]
        except Exception as e:
            return f"Error processing query: {str(e)}"
    
    def generate_pdf_report(self, analysis):
        """Generate PDF report of inventory analysis"""
        try:
            filename = "inventory_report.pdf"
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
            story.append(Paragraph("Rising Stars Inventory Report", title_style))
            story.append(Spacer(1, 20))
            
            # Report date
            story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Low stock items
            if not analysis['low_stock'].empty:
                story.append(Paragraph("Low Stock Items (Quantity < 5)", styles['Heading2']))
                low_stock_data = [['Item Name', 'Category', 'Quantity', 'Price']]
                for _, row in analysis['low_stock'].iterrows():
                    low_stock_data.append([row['Item_Name'], row['Category'], str(row['Quantity']), f"${row['Price']:.2f}"])
                
                low_stock_table = Table(low_stock_data)
                low_stock_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00ff88')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(low_stock_table)
                story.append(Spacer(1, 20))
            
            # Top sellers
            if not analysis['top_sellers'].empty:
                story.append(Paragraph("Top Sellers This Week", styles['Heading2']))
                top_sellers_data = [['Item Name', 'Category', 'Sales This Week', 'Price']]
                for _, row in analysis['top_sellers'].iterrows():
                    top_sellers_data.append([row['Item_Name'], row['Category'], str(row['Sales_Last_Week']), f"${row['Price']:.2f}"])
                
                top_sellers_table = Table(top_sellers_data)
                top_sellers_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00ff88')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(top_sellers_table)
                story.append(Spacer(1, 20))
            
            # Category summary
            story.append(Paragraph("Category Summary", styles['Heading2']))
            category_data = [['Category', 'Total Quantity', 'Total Sales', 'Avg Price']]
            for category, row in analysis['category_summary'].iterrows():
                category_data.append([category, str(int(row['Quantity'])), str(int(row['Sales_Last_Week'])), f"${row['Price']:.2f}"])
            
            category_table = Table(category_data)
            category_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00ff88')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(category_table)
            
            doc.build(story)
            return filename
            
        except Exception as e:
            st.error(f"❌ Error generating PDF report: {str(e)}")
            return None

def main():
    """Main Streamlit application"""
    
    # Initialize session state
    if 'bot' not in st.session_state:
        st.session_state.bot = InventoryBot()
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'analysis' not in st.session_state:
        st.session_state.analysis = None
    
    # Header
    st.markdown('<div class="main-header">🌟 Rising Stars Inventory Bot 📊</div>', unsafe_allow_html=True)
    
    # Sidebar for file upload
    with st.sidebar:
        st.markdown("### 📁 File Management")
        
        # Add a key to the file uploader to prevent re-processing
        if 'file_upload_key' not in st.session_state:
            st.session_state.file_upload_key = 0
            
        uploaded_file = st.file_uploader(
            "Upload inventory.xlsx", 
            type=['xlsx'],
            help="Upload a new inventory file to update the analysis",
            key=f"file_uploader_{st.session_state.file_upload_key}"
        )
        
        if uploaded_file is not None:
            try:
                # Save uploaded file
                with open("inventory.xlsx", "wb") as f:
                    f.write(uploaded_file.getbuffer())
                st.success("✅ File uploaded successfully!")
                
                # Reset analysis and bot
                st.session_state.analysis = None
                st.session_state.bot = InventoryBot()
                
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
        if os.path.exists('inventory.xlsx'):
            st.success("✅ inventory.xlsx found")
        else:
            st.error("❌ inventory.xlsx not found")
        
        # Check Ollama status
        try:
            import subprocess
            result = subprocess.run(['ollama', 'list'], capture_output=True, text=True, timeout=5)
            if 'mistral' in result.stdout:
                st.success("✅ Ollama + Mistral ready")
            else:
                st.warning("⚠️ Ollama running but Mistral not found")
        except:
            st.error("❌ Ollama not running")
            st.info("Run: ollama serve")
    
    # Main content
    if not os.path.exists('inventory.xlsx'):
        st.error("❌ Please upload an inventory.xlsx file using the sidebar or place one in the current directory.")
        st.info("The file should contain columns: Item_ID, Item_Name, Category, Quantity, Price, Last_Restock, Last_Sale, Sales_Last_Week")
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
    
    # Key Metrics
    st.markdown('<div class="section-header">📊 Key Metrics</div>', unsafe_allow_html=True)
    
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
    
    # Top Sellers and Price Suggestions
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="section-header">🏆 Top Sellers</div>', unsafe_allow_html=True)
        if not analysis['top_sellers'].empty:
            for i, (_, row) in enumerate(analysis['top_sellers'].iterrows(), 1):
                st.markdown(f"**{i}.** {row['Item_Name']} - {row['Sales_Last_Week']} sales")
        else:
            st.info("No sales data available")
    
    with col2:
        st.markdown('<div class="section-header">💰 Price Suggestions</div>', unsafe_allow_html=True)
        if not analysis['price_suggestions'].empty:
            for _, row in analysis['price_suggestions'].iterrows():
                st.markdown(f"**{row['Item_Name']}**: ${row['Price']:.2f} → ${row['Suggested_Price']:.2f} (-10%)")
        else:
            st.info("No items need price reduction")
    
    # Category Summary Table
    st.markdown('<div class="section-header">📋 Category Summary</div>', unsafe_allow_html=True)
    if not analysis['category_summary'].empty:
        st.dataframe(
            analysis['category_summary'],
            width='stretch',
            height=200
        )
    
    # Sales Prediction
    st.markdown('<div class="section-header">🔮 Next Week Sales Prediction</div>', unsafe_allow_html=True)
    if not analysis['sales_prediction'].empty:
        prediction_df = analysis['sales_prediction'][['Item_Name', 'Sales_Last_Week', 'Predicted_Next_Week']].copy()
        prediction_df['Growth'] = ((prediction_df['Predicted_Next_Week'] - prediction_df['Sales_Last_Week']) / prediction_df['Sales_Last_Week'] * 100).round(1)
        st.dataframe(prediction_df, width='stretch')
    
    # AI Chat Interface
    st.markdown('<div class="section-header">🤖 AI Assistant</div>', unsafe_allow_html=True)
    
    # Chat input
    user_question = st.text_input(
        "Ask me anything about your inventory:",
        placeholder="e.g., Which items are low in stock? What are my top sellers?",
        key="chat_input"
    )
    
    if st.button("Ask AI Assistant", type="primary"):
        if user_question and st.session_state.bot.qa_chain:
            with st.spinner("🤔 Thinking..."):
                response = st.session_state.bot.query_inventory(user_question)
                st.session_state.chat_history.append({"question": user_question, "answer": response})
    
    # Display chat history
    if st.session_state.chat_history:
        st.markdown("### 💬 Chat History")
        for i, chat in enumerate(reversed(st.session_state.chat_history[-5:])):  # Show last 5 conversations
            with st.expander(f"Q: {chat['question']}"):
                st.write(chat['answer'])
    
    # PDF Report Generation
    st.markdown('<div class="section-header">📄 Generate Report</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        if st.button("📊 Generate PDF Report", type="secondary"):
            with st.spinner("🔄 Generating PDF report..."):
                filename = st.session_state.bot.generate_pdf_report(analysis)
                if filename:
                    st.success(f"✅ Report generated: {filename}")
                    
                    # Provide download link
                    with open(filename, "rb") as pdf_file:
                        st.download_button(
                            label="📥 Download Report",
                            data=pdf_file.read(),
                            file_name=filename,
                            mime="application/pdf"
                        )
    
    with col2:
        st.info("💡 The PDF report includes low stock items, top sellers, category summary, and key insights for store management.")

if __name__ == "__main__":
    main()
