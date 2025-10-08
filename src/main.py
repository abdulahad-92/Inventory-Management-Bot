"""
Main Application Entry Point

This module serves as the main entry point for the Enhanced Inventory Bot application.
It integrates all modules and provides the main application interface.
"""

import sys
import os
import logging
from typing import Dict, Any, Optional
from datetime import datetime
import streamlit as st

# Add src to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.question_classifier import QuestionClassifier
from core.business_context import BusinessContextManager
from core.hybrid_router import HybridRouter
from data.rag_handler import RAGHandler
from data.data_processor import DataProcessor
from data.store_manager import StoreManager
from ai.ollama_client import OllamaClient
from ai.strategy_engine import StrategyEngine
from ai.response_generator import ResponseGenerator, ResponseType
from ui.chat_interface import ChatInterface
from ui.file_uploader import FileUploader
from ui.dashboard import Dashboard
from utils.config import Config
from utils.logger import Logger, log_function_calls
from utils.validators import InputValidator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedInventoryBot:
    """
    Main application class for the Enhanced Inventory Bot.
    
    Integrates all modules and provides the main application interface
    with hybrid intelligence system and multi-store support.
    """
    
    def __init__(self):
        """Initialize the Enhanced Inventory Bot application."""
        try:
            # Initialize configuration
            self.config = Config()
            
            # Initialize logger
            self.logger = Logger(
                name="inventory_bot",
                log_level=self.config.get("logging.level", "INFO"),
                log_file=self.config.get("logging.file_path", "./logs/app.log")
            )
            
            # Initialize core components
            self.question_classifier = QuestionClassifier()
            self.business_context = BusinessContextManager()
            self.hybrid_router = HybridRouter()
            
            # Initialize data components
            self.data_processor = DataProcessor()
            self.store_manager = StoreManager()
            self.rag_handler = RAGHandler()
            
            # Initialize AI components
            self.ollama_client = OllamaClient(
                base_url=self.config.get("ollama.base_url", "http://localhost:11434"),
                default_model=self.config.get("ollama.default_model", "tinyllama")
            )
            self.strategy_engine = StrategyEngine(self.ollama_client)
            self.response_generator = ResponseGenerator()
            
            # Initialize UI components
            self.chat_interface = ChatInterface()
            self.file_uploader = FileUploader(
                on_upload_callback=self._on_file_upload
            )
            self.dashboard = Dashboard()
            
            # Initialize utilities
            self.validator = InputValidator()
            
            # Set up hybrid router with handlers
            self.hybrid_router.set_handlers(
                rag_handler=self.rag_handler,
                strategy_engine=self.strategy_engine,
                general_handler=self._create_general_handler()
            )
            
            # Application state
            self.current_store_id = "default"
            self.is_initialized = False
            
            self.logger.info("Enhanced Inventory Bot initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Error initializing application: {e}")
            raise
    
    def _create_general_handler(self):
        """Create a general conversation handler."""
        def handle_general_query(question: str, store_context):
            """Handle general conversation queries."""
            try:
                # Simple general responses
                general_responses = {
                    "hello": "Hello! I'm your Enhanced Inventory Bot. How can I help you today?",
                    "hi": "Hi there! I'm here to help with your inventory management needs.",
                    "help": "I can help you with:\n- 📊 Data Analysis: Stock levels, sales data\n- 🎯 Business Strategy: Profit optimization, supplier negotiation\n- 💬 General Questions: Store management advice",
                    "what can you do": "I'm an AI-powered inventory management assistant. I can analyze your data, provide business strategies, and answer questions about your store operations.",
                    "thank you": "You're welcome! I'm here whenever you need help with your inventory management.",
                    "goodbye": "Goodbye! Feel free to come back anytime you need assistance."
                }
                
                question_lower = question.lower().strip()
                
                # Find best matching response
                for key, response in general_responses.items():
                    if key in question_lower:
                        return response
                
                # Default response
                return "I'm here to help with your inventory management needs. You can ask me about stock levels, business strategies, or general store management questions."
                
            except Exception as e:
                self.logger.error(f"Error in general handler: {e}")
                return "I apologize, but I encountered an error processing your question. Please try again."
        
        return type('GeneralHandler', (), {'process_general_query': handle_general_query})()
    
    def _on_file_upload(self, upload_result):
        """Handle file upload callback."""
        try:
            if upload_result.success:
                self.logger.info(f"File uploaded successfully: {upload_result.file_name}")
                
                # Process the uploaded file
                if upload_result.data_frame is not None:
                    # Initialize RAG with new data
                    self.rag_handler.initialize(upload_result.data_frame)
                    
                    # Update store data
                    store_data = {
                        'store_id': self.current_store_id,
                        'store_name': f"Store {self.current_store_id}",
                        'inventory_df': upload_result.data_frame
                    }
                    
                    # Store in session state
                    st.session_state['current_store_data'] = store_data
                    
                    self.logger.info(f"RAG system initialized with {len(upload_result.data_frame)} items")
                else:
                    self.logger.warning("No data frame in upload result")
            else:
                self.logger.error(f"File upload failed: {upload_result.error_message}")
                
        except Exception as e:
            self.logger.error(f"Error handling file upload: {e}")
    
    @log_function_calls
    def process_user_question(self, question: str) -> Dict[str, Any]:
        """
        Process a user question through the hybrid intelligence system.
        
        Args:
            question: User's question
            
        Returns:
            Response dictionary with content and metadata
        """
        try:
            # Get current store data
            store_data = st.session_state.get('current_store_data', {
                'store_id': self.current_store_id,
                'store_name': f"Store {self.current_store_id}",
                'inventory_df': None
            })
            
            # Process through hybrid router
            response = self.hybrid_router.process_question(question, store_data)
            
            # Generate formatted response
            response_type = ResponseType(response.get('route_type', 'general'))
            formatted_response = self.response_generator.generate_response(
                content=response.get('response', 'No response generated'),
                response_type=response_type,
                confidence=response.get('confidence', 0.0),
                source=response.get('handler', 'unknown'),
                processing_time_ms=0,  # Could be calculated
                variables_used=response.get('keywords', [])
            )
            
            return formatted_response
            
        except Exception as e:
            self.logger.error(f"Error processing user question: {e}")
            return self.response_generator.generate_error_response(
                f"Error processing your question: {str(e)}"
            )
    
    def render_main_interface(self):
        """Render the main application interface."""
        try:
            # Set page config
            st.set_page_config(
                page_title=self.config.get("streamlit.page_title", "Enhanced Inventory Bot"),
                page_icon=self.config.get("streamlit.page_icon", "📊"),
                layout=self.config.get("streamlit.layout", "wide"),
                initial_sidebar_state=self.config.get("streamlit.sidebar_state", "expanded")
            )
            
            # Main interface
            tab1, tab2, tab3, tab4 = st.tabs(["💬 Chat", "📊 Dashboard", "📁 Upload", "⚙️ Settings"])
            
            with tab1:
                self._render_chat_tab()
            
            with tab2:
                self._render_dashboard_tab()
            
            with tab3:
                self._render_upload_tab()
            
            with tab4:
                self._render_settings_tab()
            
        except Exception as e:
            self.logger.error(f"Error rendering main interface: {e}")
            st.error(f"Error loading interface: {str(e)}")
    
    def _render_chat_tab(self):
        """Render the chat interface tab."""
        try:
            # Chat interface
            user_message = self.chat_interface.render_chat_interface(
                on_message_send=self._handle_user_message
            )
            
            # Chat sidebar
            self.chat_interface.render_chat_sidebar()
            
        except Exception as e:
            self.logger.error(f"Error rendering chat tab: {e}")
            st.error("Error loading chat interface")
    
    def _render_dashboard_tab(self):
        """Render the dashboard tab."""
        try:
            # Get current store data
            store_data = st.session_state.get('current_store_data')
            
            # Render dashboard
            self.dashboard.render_main_dashboard(store_data)
            
        except Exception as e:
            self.logger.error(f"Error rendering dashboard tab: {e}")
            st.error("Error loading dashboard")
    
    def _render_upload_tab(self):
        """Render the file upload tab."""
        try:
            # File uploader
            upload_result = self.file_uploader.render_file_uploader(
                title="Upload Inventory Data",
                help_text="Upload your inventory data file to get started with analysis and insights."
            )
            
            # Upload history
            self.file_uploader.render_upload_history()
            
        except Exception as e:
            self.logger.error(f"Error rendering upload tab: {e}")
            st.error("Error loading upload interface")
    
    def _render_settings_tab(self):
        """Render the settings tab."""
        try:
            st.header("⚙️ Application Settings")
            
            # System status
            self._render_system_status()
            
            # Configuration settings
            self._render_configuration_settings()
            
            # Store management
            self._render_store_management()
            
        except Exception as e:
            self.logger.error(f"Error rendering settings tab: {e}")
            st.error("Error loading settings")
    
    def _handle_user_message(self, message: str):
        """Handle user message from chat interface."""
        try:
            # Add user message to chat
            self.chat_interface.add_user_message(message)
            
            # Show typing indicator
            self.chat_interface.show_typing_indicator()
            
            # Process the question
            response = self.process_user_question(message)
            
            # Add assistant response to chat
            self.chat_interface.add_assistant_message(
                response.get('content', 'No response generated'),
                response.get('metadata', {})
            )
            
        except Exception as e:
            self.logger.error(f"Error handling user message: {e}")
            self.chat_interface.add_assistant_message(
                f"Error processing your message: {str(e)}"
            )
    
    def _render_system_status(self):
        """Render system status information."""
        try:
            st.subheader("🔍 System Status")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                # Ollama status
                ollama_health = self.ollama_client.health_check()
                if ollama_health['available']:
                    st.success("✅ Ollama: Connected")
                else:
                    st.error("❌ Ollama: Disconnected")
            
            with col2:
                # RAG status
                rag_stats = self.rag_handler.get_stats()
                if rag_stats.get('initialized', False):
                    st.success("✅ RAG: Initialized")
                else:
                    st.warning("⚠️ RAG: Not initialized")
            
            with col3:
                # Store status
                store_stats = self.store_manager.get_manager_stats()
                st.info(f"🏪 Stores: {store_stats.get('total_stores', 0)}")
            
        except Exception as e:
            self.logger.error(f"Error rendering system status: {e}")
    
    def _render_configuration_settings(self):
        """Render configuration settings."""
        try:
            st.subheader("⚙️ Configuration")
            
            # Ollama settings
            with st.expander("🤖 Ollama Settings", expanded=False):
                base_url = st.text_input("Base URL", value=self.config.get("ollama.base_url"))
                model = st.text_input("Default Model", value=self.config.get("ollama.default_model"))
                
                if st.button("Update Ollama Settings"):
                    self.config.set("ollama.base_url", base_url)
                    self.config.set("ollama.default_model", model)
                    st.success("Settings updated!")
            
            # Logging settings
            with st.expander("📝 Logging Settings", expanded=False):
                log_level = st.selectbox("Log Level", ["DEBUG", "INFO", "WARNING", "ERROR"])
                
                if st.button("Update Logging Settings"):
                    self.config.set("logging.level", log_level)
                    st.success("Logging settings updated!")
            
        except Exception as e:
            self.logger.error(f"Error rendering configuration settings: {e}")
    
    def _render_store_management(self):
        """Render store management interface."""
        try:
            st.subheader("🏪 Store Management")
            
            # Create new store
            with st.expander("➕ Create New Store", expanded=False):
                store_id = st.text_input("Store ID")
                store_name = st.text_input("Store Name")
                store_type = st.selectbox("Store Type", ["retail", "outlet", "online", "warehouse"])
                
                if st.button("Create Store"):
                    if store_id and store_name:
                        success = self.store_manager.create_store(store_id, store_name, store_type)
                        if success:
                            st.success(f"Store '{store_name}' created successfully!")
                        else:
                            st.error("Failed to create store")
                    else:
                        st.error("Please fill in all required fields")
            
            # Store list
            with st.expander("📋 Store List", expanded=True):
                stores = self.store_manager.get_store_list()
                if stores:
                    for store in stores:
                        col1, col2, col3 = st.columns([2, 1, 1])
                        with col1:
                            st.write(f"**{store['store_name']}** ({store['store_id']})")
                        with col2:
                            st.write(f"Type: {store['store_type']}")
                        with col3:
                            if st.button("Load", key=f"load_{store['store_id']}"):
                                self.store_manager.load_store(store['store_id'])
                                st.success(f"Loaded store: {store['store_name']}")
                else:
                    st.info("No stores available")
            
        except Exception as e:
            self.logger.error(f"Error rendering store management: {e}")
    
    def get_application_stats(self) -> Dict[str, Any]:
        """Get application statistics."""
        try:
            return {
                "app_name": self.config.get("app_name", "Enhanced Inventory Bot"),
                "version": self.config.get("version", "1.0.0"),
                "environment": self.config.get("environment", "development"),
                "initialized": self.is_initialized,
                "current_store": self.current_store_id,
                "ollama_available": self.ollama_client.is_available(),
                "rag_initialized": self.rag_handler.get_stats().get('initialized', False),
                "stores_count": len(self.store_manager.get_store_list()),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.error(f"Error getting application stats: {e}")
            return {"error": str(e)}

def main():
    """Main application entry point."""
    try:
        # Create application instance
        app = EnhancedInventoryBot()
        
        # Render main interface
        app.render_main_interface()
        
    except Exception as e:
        st.error(f"Failed to start application: {str(e)}")
        logger.error(f"Application startup failed: {e}")

if __name__ == "__main__":
    main()
