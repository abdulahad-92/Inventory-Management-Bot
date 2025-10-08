"""
Test cases for the Hybrid Router module.
"""

import pytest
import sys
import os
from unittest.mock import Mock, MagicMock

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.hybrid_router import HybridRouter, RouteType, RouteResult
from core.question_classifier import ClassificationResult

class TestHybridRouter:
    """Test cases for HybridRouter class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.router = HybridRouter()
        
        # Mock handlers
        self.mock_rag_handler = Mock()
        self.mock_strategy_engine = Mock()
        self.mock_general_handler = Mock()
        
        # Set up mock responses
        self.mock_rag_handler.process_query.return_value = "RAG response"
        self.mock_strategy_engine.process_strategy_query.return_value = "Strategy response"
        self.mock_general_handler.process_general_query.return_value = "General response"
        
        # Set handlers
        self.router.set_handlers(
            rag_handler=self.mock_rag_handler,
            strategy_engine=self.mock_strategy_engine,
            general_handler=self.mock_general_handler
        )
    
    def test_data_query_routing(self):
        """Test routing of data queries."""
        question = "What's my current stock level?"
        store_data = {
            'store_id': 'test_store',
            'store_name': 'Test Store',
            'inventory_df': Mock()
        }
        
        result = self.router.route_question(question, store_data)
        
        assert result.route_type == RouteType.DATA_QUERY
        assert result.handler == "rag"
        assert result.confidence > 0.5
        assert "question" in result.context
        assert "store_context" in result.context
    
    def test_strategy_query_routing(self):
        """Test routing of strategy queries."""
        question = "How can I increase my profits?"
        store_data = {
            'store_id': 'test_store',
            'store_name': 'Test Store',
            'inventory_df': Mock()
        }
        
        result = self.router.route_question(question, store_data)
        
        assert result.route_type == RouteType.STRATEGY_QUERY
        assert result.handler == "strategy"
        assert result.confidence > 0.5
        assert "template_name" in result.context
        assert "strategy_context" in result.context
    
    def test_general_query_routing(self):
        """Test routing of general queries."""
        question = "Hello, how are you?"
        store_data = {
            'store_id': 'test_store',
            'store_name': 'Test Store',
            'inventory_df': Mock()
        }
        
        result = self.router.route_question(question, store_data)
        
        assert result.route_type == RouteType.GENERAL
        assert result.handler == "general"
        assert result.confidence > 0.3
    
    def test_template_selection(self):
        """Test strategy template selection."""
        # Test profit maximization template
        question = "How can I maximize my profits?"
        keywords = ["profit", "maximize"]
        template = self.router._select_strategy_template(question, keywords)
        assert template == "profit_maximization"
        
        # Test supplier negotiation template
        question = "How should I negotiate with suppliers?"
        keywords = ["negotiate", "supplier"]
        template = self.router._select_strategy_template(question, keywords)
        assert template == "supplier_negotiation"
        
        # Test holiday planning template
        question = "What's my holiday strategy?"
        keywords = ["holiday", "strategy"]
        template = self.router._select_strategy_template(question, keywords)
        assert template == "holiday_planning"
    
    def test_process_question_data_query(self):
        """Test processing data queries."""
        question = "What's my inventory level?"
        store_data = {
            'store_id': 'test_store',
            'store_name': 'Test Store',
            'inventory_df': Mock()
        }
        
        result = self.router.process_question(question, store_data)
        
        assert result["route_type"] == "data_query"
        assert result["handler"] == "rag"
        assert result["response"] == "RAG response"
        assert result["confidence"] > 0.5
        
        # Verify RAG handler was called
        self.mock_rag_handler.process_query.assert_called_once()
    
    def test_process_question_strategy_query(self):
        """Test processing strategy queries."""
        question = "How can I increase my profit margins?"
        store_data = {
            'store_id': 'test_store',
            'store_name': 'Test Store',
            'inventory_df': Mock()
        }
        
        result = self.router.process_question(question, store_data)
        
        assert result["route_type"] == "strategy_query"
        assert result["handler"] == "strategy"
        assert result["response"] == "Strategy response"
        assert result["confidence"] > 0.5
        
        # Verify strategy engine was called
        self.mock_strategy_engine.process_strategy_query.assert_called_once()
    
    def test_process_question_general_query(self):
        """Test processing general queries."""
        question = "Hello there!"
        store_data = {
            'store_id': 'test_store',
            'store_name': 'Test Store',
            'inventory_df': Mock()
        }
        
        result = self.router.process_question(question, store_data)
        
        assert result["route_type"] == "general"
        assert result["handler"] == "general"
        assert result["response"] == "General response"
        assert result["confidence"] > 0.3
        
        # Verify general handler was called
        self.mock_general_handler.process_general_query.assert_called_once()
    
    def test_fallback_when_handlers_unavailable(self):
        """Test fallback when handlers are not available."""
        # Create router without handlers
        router = HybridRouter()
        
        question = "What's my stock level?"
        store_data = {
            'store_id': 'test_store',
            'store_name': 'Test Store',
            'inventory_df': Mock()
        }
        
        result = router.process_question(question, store_data)
        
        assert result["route_type"] == "data_query"
        assert result["handler"] == "fallback"
        assert "I'd be happy to help with inventory data questions" in result["response"]
    
    def test_error_handling(self):
        """Test error handling in routing."""
        # Test with invalid store data
        question = "What's my stock level?"
        store_data = None
        
        result = self.router.process_question(question, store_data)
        
        # Should still return a result, even if it's a fallback
        assert "response" in result
        assert "route_type" in result
    
    def test_handler_setting(self):
        """Test setting handlers."""
        router = HybridRouter()
        
        # Initially no handlers
        assert router.rag_handler is None
        assert router.strategy_engine is None
        assert router.general_handler is None
        
        # Set handlers
        router.set_handlers(
            rag_handler=self.mock_rag_handler,
            strategy_engine=self.mock_strategy_engine,
            general_handler=self.mock_general_handler
        )
        
        assert router.rag_handler == self.mock_rag_handler
        assert router.strategy_engine == self.mock_strategy_engine
        assert router.general_handler == self.mock_general_handler
    
    def test_routing_stats(self):
        """Test routing statistics."""
        stats = self.router.get_routing_stats()
        
        assert "available_handlers" in stats
        assert "classifier_stats" in stats
        assert "templates_available" in stats
        
        assert stats["available_handlers"]["rag"] == True
        assert stats["available_handlers"]["strategy"] == True
        assert stats["available_handlers"]["general"] == True
    
    def test_fallback_response_update(self):
        """Test updating fallback responses."""
        new_response = "Custom fallback response"
        self.router.update_fallback_response(RouteType.DATA_QUERY, new_response)
        
        assert self.router.fallback_responses[RouteType.DATA_QUERY] == new_response
    
    def test_empty_question_handling(self):
        """Test handling of empty questions."""
        question = ""
        store_data = {
            'store_id': 'test_store',
            'store_name': 'Test Store',
            'inventory_df': Mock()
        }
        
        result = self.router.process_question(question, store_data)
        
        # Should handle gracefully
        assert "response" in result
        assert "route_type" in result
    
    def test_high_confidence_routing(self):
        """Test routing with high confidence classifications."""
        # Mock high confidence classification
        high_confidence_classification = ClassificationResult(
            category="data_query",
            confidence=0.95,
            keywords=["stock", "inventory"],
            reasoning="High confidence data query"
        )
        
        # Mock the classifier to return high confidence
        self.router.classifier.classify = Mock(return_value=high_confidence_classification)
        
        question = "What's my stock level?"
        store_data = {
            'store_id': 'test_store',
            'store_name': 'Test Store',
            'inventory_df': Mock()
        }
        
        result = self.router.process_question(question, store_data)
        
        assert result["confidence"] == 0.95
        assert result["route_type"] == "data_query"
    
    def test_context_generation(self):
        """Test that proper context is generated for routing."""
        question = "What's my inventory level?"
        store_data = {
            'store_id': 'test_store',
            'store_name': 'Test Store',
            'inventory_df': Mock()
        }
        
        route_result = self.router.route_question(question, store_data)
        
        # Check that context contains required fields
        context = route_result.context
        assert "question" in context
        assert "store_context" in context
        assert "inventory_data" in context
        assert "classification" in context
        assert "keywords" in context
        assert "confidence" in context

if __name__ == "__main__":
    pytest.main([__file__])
