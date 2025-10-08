"""
Integration Tests for Enhanced Inventory Bot

This module provides comprehensive integration tests for all modules
and the main application functionality.
"""

import pytest
import sys
import os
import pandas as pd
import tempfile
from datetime import datetime

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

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
from utils.logger import Logger
from utils.validators import InputValidator

class TestIntegration:
    """Integration tests for the Enhanced Inventory Bot."""
    
    def setup_method(self):
        """Set up test fixtures."""
        # Create test data
        self.test_data = pd.DataFrame({
            'Item_ID': [1, 2, 3, 4, 5],
            'Item_Name': ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Headphones'],
            'Category': ['Electronics', 'Electronics', 'Electronics', 'Electronics', 'Electronics'],
            'Quantity': [10, 50, 25, 15, 30],
            'Price': [999.99, 29.99, 79.99, 299.99, 149.99],
            'Cost_Price': [800.00, 20.00, 50.00, 200.00, 100.00],
            'Sales_Last_Week': [2, 10, 5, 3, 8],
            'Supplier': ['TechCorp', 'TechCorp', 'TechCorp', 'TechCorp', 'TechCorp']
        })
        
        # Initialize components
        self.question_classifier = QuestionClassifier()
        self.business_context = BusinessContextManager()
        self.data_processor = DataProcessor()
        self.validator = InputValidator()
        self.response_generator = ResponseGenerator()
    
    def test_question_classification_integration(self):
        """Test question classification integration."""
        # Test data questions
        data_questions = [
            "What's my current stock level?",
            "How many laptops do I have?",
            "Show me sales data for last week"
        ]
        
        for question in data_questions:
            result = self.question_classifier.classify(question)
            assert result.category == "data_query"
            assert result.confidence > 0.5
        
        # Test strategy questions
        strategy_questions = [
            "How can I increase my profits?",
            "What's my holiday strategy?",
            "How should I negotiate with suppliers?"
        ]
        
        for question in strategy_questions:
            result = self.question_classifier.classify(question)
            assert result.category == "strategy_query"
            assert result.confidence > 0.5
    
    def test_business_context_integration(self):
        """Test business context integration."""
        # Test store context generation
        store_data = {
            'store_id': 'test_store',
            'store_name': 'Test Store',
            'inventory_df': self.test_data
        }
        
        store_context = self.business_context.get_store_context(store_data)
        assert store_context.store_id == 'test_store'
        assert store_context.total_items == 5
        assert 'Electronics' in store_context.categories
        
        # Test template processing
        template = self.business_context.get_template("profit_maximization")
        assert template is not None
        assert template.name == "Profit Maximization"
        
        # Test template variables
        variables = {
            'top_category': 'Electronics',
            'top_margin': 25.0,
            'avg_profit_margin': 20.0
        }
        
        processed = self.business_context.process_template("profit_maximization", variables)
        assert "Electronics" in processed
        assert "25.0%" in processed
    
    def test_data_processing_integration(self):
        """Test data processing integration."""
        # Test data validation
        validation_result = self.validator.validate_dataframe(self.test_data)
        assert validation_result.is_valid
        assert len(validation_result.errors) == 0
        
        # Test data summary
        summary = self.data_processor.get_data_summary(self.test_data)
        assert summary['total_items'] == 5
        assert summary['required_columns_present'] == True
        assert 'Electronics' in summary['categories']
    
    def test_rag_handler_integration(self):
        """Test RAG handler integration."""
        # Initialize RAG handler
        rag_handler = RAGHandler()
        
        # Test initialization
        success = rag_handler.initialize(self.test_data)
        assert success
        
        # Test query processing
        response = rag_handler.process_query("What's my stock level?")
        assert isinstance(response, str)
        assert len(response) > 0
        
        # Test stats
        stats = rag_handler.get_stats()
        assert stats['initialized'] == True
        assert stats['total_documents'] > 0
    
    def test_ollama_client_integration(self):
        """Test Ollama client integration."""
        # Initialize Ollama client
        ollama_client = OllamaClient()
        
        # Test availability check
        is_available = ollama_client.is_available()
        # Note: This will be False in test environment without Ollama running
        
        # Test model list
        models = ollama_client.get_available_models()
        assert isinstance(models, list)
        
        # Test health check
        health = ollama_client.health_check()
        assert 'available' in health
        assert 'timestamp' in health
    
    def test_strategy_engine_integration(self):
        """Test strategy engine integration."""
        # Initialize strategy engine
        strategy_engine = StrategyEngine()
        
        # Test template selection
        template_name = strategy_engine._select_strategy_template(
            "How can I increase profits?", ["profit", "increase"]
        )
        assert template_name == "profit_maximization"
        
        # Test variable generation
        variables = strategy_engine._generate_template_variables(
            "profit_maximization", self.test_data, "How can I increase profits?"
        )
        assert 'total_items' in variables
        assert 'avg_profit_margin' in variables
    
    def test_response_generator_integration(self):
        """Test response generator integration."""
        # Test data response generation
        data_response = self.response_generator.generate_data_response(
            data=self.test_data.head(3),
            analysis="This is test data analysis",
            confidence=0.9
        )
        assert data_response['route_type'] == 'data_query'
        assert data_response['confidence'] == 0.9
        assert 'validation' in data_response
        
        # Test strategy response generation
        strategy_response = self.response_generator.generate_strategy_response(
            strategy="Test strategy content",
            template_used="profit_maximization",
            confidence=0.8
        )
        assert strategy_response['route_type'] == 'strategy_query'
        assert strategy_response['confidence'] == 0.8
    
    def test_hybrid_router_integration(self):
        """Test hybrid router integration."""
        # Initialize router
        router = HybridRouter()
        
        # Test question routing
        store_data = {
            'store_id': 'test_store',
            'store_name': 'Test Store',
            'inventory_df': self.test_data
        }
        
        # Test data query routing
        data_result = router.route_question("What's my stock level?", store_data)
        assert data_result.route_type.value == "data_query"
        assert data_result.handler == "rag"
        
        # Test strategy query routing
        strategy_result = router.route_question("How can I increase profits?", store_data)
        assert strategy_result.route_type.value == "strategy_query"
        assert strategy_result.handler == "strategy"
    
    def test_store_manager_integration(self):
        """Test store manager integration."""
        # Create temporary directory for testing
        with tempfile.TemporaryDirectory() as temp_dir:
            # Initialize store manager
            store_manager = StoreManager(base_data_path=temp_dir)
            
            # Test store creation
            success = store_manager.create_store(
                store_id="test_store",
                store_name="Test Store",
                store_type="retail"
            )
            assert success
            
            # Test store loading
            load_success = store_manager.load_store("test_store")
            assert load_success
            
            # Test store list
            stores = store_manager.get_store_list()
            assert len(stores) == 1
            assert stores[0]['store_id'] == 'test_store'
    
    def test_file_uploader_integration(self):
        """Test file uploader integration."""
        # Create temporary file
        with tempfile.NamedTemporaryFile(suffix='.csv', delete=False) as temp_file:
            # Write test data to CSV
            self.test_data.to_csv(temp_file.name, index=False)
            temp_file_path = temp_file.name
        
        try:
            # Test file validation
            validation_result = self.validator.validate_file(temp_file_path)
            assert validation_result.is_valid
            assert len(validation_result.errors) == 0
            
            # Test data loading
            df, errors = self.data_processor.load_inventory_data(temp_file_path)
            assert df is not None
            assert len(df) == 5
            assert len(errors) == 0
            
        finally:
            # Clean up
            os.unlink(temp_file_path)
    
    def test_config_integration(self):
        """Test configuration integration."""
        # Initialize config
        config = Config()
        
        # Test configuration loading
        app_name = config.get("app_name")
        assert app_name is not None
        
        # Test configuration setting
        success = config.set("test_key", "test_value")
        assert success
        
        # Test configuration getting
        value = config.get("test_key")
        assert value == "test_value"
    
    def test_logger_integration(self):
        """Test logger integration."""
        # Initialize logger
        logger = Logger(name="test_logger")
        
        # Test logging
        logger.info("Test info message")
        logger.warning("Test warning message")
        logger.error("Test error message")
        
        # Test performance logging
        logger.log_performance("test_operation", 100.0, {"test": "data"})
        
        # Test stats
        stats = logger.get_log_stats()
        assert 'log_file' in stats
        assert 'log_level' in stats
    
    def test_end_to_end_workflow(self):
        """Test complete end-to-end workflow."""
        # 1. Initialize components
        question_classifier = QuestionClassifier()
        business_context = BusinessContextManager()
        data_processor = DataProcessor()
        validator = InputValidator()
        response_generator = ResponseGenerator()
        
        # 2. Process data
        validation_result = validator.validate_dataframe(self.test_data)
        assert validation_result.is_valid
        
        # 3. Generate store context
        store_data = {
            'store_id': 'test_store',
            'store_name': 'Test Store',
            'inventory_df': self.test_data
        }
        store_context = business_context.get_store_context(store_data)
        
        # 4. Classify question
        question = "What's my current stock level?"
        classification = question_classifier.classify(question)
        assert classification.category == "data_query"
        
        # 5. Generate response
        response = response_generator.generate_data_response(
            data=self.test_data,
            analysis="Stock level analysis",
            confidence=classification.confidence
        )
        assert response['route_type'] == 'data_query'
        assert response['confidence'] > 0.5
    
    def test_error_handling(self):
        """Test error handling across modules."""
        # Test with invalid data
        invalid_data = pd.DataFrame({'invalid_column': [1, 2, 3]})
        
        # Test validation
        validation_result = self.validator.validate_dataframe(
            invalid_data, 
            required_columns=['Item_ID', 'Item_Name']
        )
        assert not validation_result.is_valid
        assert len(validation_result.errors) > 0
        
        # Test with empty data
        empty_data = pd.DataFrame()
        validation_result = self.validator.validate_dataframe(empty_data)
        assert not validation_result.is_valid
        
        # Test with None input
        result = self.question_classifier.classify("")
        assert result.category == "general"
        assert result.confidence == 0.0
    
    def test_performance_metrics(self):
        """Test performance metrics collection."""
        # Test logger performance tracking
        logger = Logger(name="perf_test")
        
        # Log multiple performance entries
        for i in range(10):
            logger.log_performance(f"operation_{i}", i * 10.0)
        
        # Get performance stats
        stats = logger.get_performance_stats()
        assert stats['total_operations'] == 10
        assert stats['average_duration_ms'] > 0
        assert 'operations_by_type' in stats
    
    def test_memory_management(self):
        """Test memory management and cleanup."""
        # Test large data handling
        large_data = pd.DataFrame({
            'Item_ID': range(1000),
            'Item_Name': [f'Item_{i}' for i in range(1000)],
            'Category': ['Electronics'] * 1000,
            'Quantity': [10] * 1000,
            'Price': [100.0] * 1000
        })
        
        # Test validation with large data
        validation_result = self.validator.validate_dataframe(large_data)
        assert validation_result.is_valid
        
        # Test data summary with large data
        summary = self.data_processor.get_data_summary(large_data)
        assert summary['total_items'] == 1000
        assert summary['memory_usage'] > 0

if __name__ == "__main__":
    pytest.main([__file__])
