"""
Test cases for the Question Classifier module.
"""

import pytest
import sys
import os

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.question_classifier import QuestionClassifier, ClassificationResult

class TestQuestionClassifier:
    """Test cases for QuestionClassifier class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.classifier = QuestionClassifier()
    
    def test_data_question_classification(self):
        """Test classification of data-related questions."""
        test_cases = [
            ("What's my current stock level?", "data_query"),
            ("How many items do I have in inventory?", "data_query"),
            ("What's the price of laptop?", "data_query"),
            ("Show me sales data for last week", "data_query"),
            ("Which category has the most items?", "data_query"),
            ("List all products with low stock", "data_query"),
            ("What's the revenue for electronics?", "data_query")
        ]
        
        for question, expected_category in test_cases:
            result = self.classifier.classify(question)
            assert result.category == expected_category, f"Failed for: {question}"
            assert result.confidence > 0.5, f"Low confidence for: {question}"
    
    def test_strategy_question_classification(self):
        """Test classification of strategy-related questions."""
        test_cases = [
            ("How can I increase my profits?", "strategy_query"),
            ("What's the best strategy for holiday sales?", "strategy_query"),
            ("How should I negotiate with suppliers?", "strategy_query"),
            ("What marketing approach should I use?", "strategy_query"),
            ("How can I optimize my inventory?", "strategy_query"),
            ("What's the best way to grow my business?", "strategy_query"),
            ("How should I plan for the next quarter?", "strategy_query")
        ]
        
        for question, expected_category in test_cases:
            result = self.classifier.classify(question)
            assert result.category == expected_category, f"Failed for: {question}"
            assert result.confidence > 0.5, f"Low confidence for: {question}"
    
    def test_general_question_classification(self):
        """Test classification of general conversation questions."""
        test_cases = [
            ("Hello, how are you?", "general"),
            ("Hi there!", "general"),
            ("Thank you for your help", "general"),
            ("What can you do for me?", "general"),
            ("Good morning!", "general"),
            ("Can you help me?", "general")
        ]
        
        for question, expected_category in test_cases:
            result = self.classifier.classify(question)
            assert result.category == expected_category, f"Failed for: {question}"
            assert result.confidence > 0.3, f"Low confidence for: {question}"
    
    def test_empty_question(self):
        """Test handling of empty or whitespace questions."""
        test_cases = ["", "   ", "\n", "\t"]
        
        for question in test_cases:
            result = self.classifier.classify(question)
            assert result.category == "general"
            assert result.confidence == 0.0
    
    def test_confidence_scoring(self):
        """Test that confidence scores are reasonable."""
        questions = [
            "What's my stock level?",  # Should have high confidence for data
            "How can I increase profits?",  # Should have high confidence for strategy
            "Hello there",  # Should have medium confidence for general
            "Random question about nothing"  # Should have low confidence
        ]
        
        for question in questions:
            result = self.classifier.classify(question)
            assert 0.0 <= result.confidence <= 1.0, f"Invalid confidence for: {question}"
            assert isinstance(result.keywords, list), f"Keywords should be list for: {question}"
            assert isinstance(result.reasoning, str), f"Reasoning should be string for: {question}"
    
    def test_keyword_extraction(self):
        """Test that keywords are properly extracted."""
        result = self.classifier.classify("What's my stock level and sales data?")
        assert "stock" in result.keywords
        assert "sales" in result.keywords
        assert len(result.keywords) > 0
    
    def test_quick_check_methods(self):
        """Test the quick check methods."""
        # Data question
        assert self.classifier.is_data_question("What's my inventory?")
        assert not self.classifier.is_data_question("Hello there")
        
        # Strategy question
        assert self.classifier.is_strategy_question("How can I increase profits?")
        assert not self.classifier.is_strategy_question("What's my stock?")
        
        # General question
        assert self.classifier.is_general_question("Hello there")
        assert not self.classifier.is_general_question("What's my inventory?")
    
    def test_custom_keywords(self):
        """Test adding custom keywords."""
        # Add custom data keywords
        self.classifier.add_custom_keywords("data", ["custom_item", "special_product"])
        
        # Test that custom keywords work
        result = self.classifier.classify("What about my custom_item?")
        assert "custom_item" in result.keywords
    
    def test_classification_stats(self):
        """Test classification statistics."""
        stats = self.classifier.get_classification_stats()
        
        assert "data_keywords" in stats
        assert "strategy_keywords" in stats
        assert "general_keywords" in stats
        assert "total_patterns" in stats
        
        assert stats["data_keywords"] > 0
        assert stats["strategy_keywords"] > 0
        assert stats["general_keywords"] > 0
        assert stats["total_patterns"] > 0
    
    def test_edge_cases(self):
        """Test edge cases and unusual inputs."""
        # Very long question
        long_question = "What is the " + "inventory " * 100 + "level?"
        result = self.classifier.classify(long_question)
        assert result.category == "data_query"
        
        # Question with special characters
        special_question = "What's my stock level? @#$%^&*()"
        result = self.classifier.classify(special_question)
        assert result.category == "data_query"
        
        # Mixed case question
        mixed_case = "WHAT'S MY STOCK LEVEL?"
        result = self.classifier.classify(mixed_case)
        assert result.category == "data_query"
    
    def test_ambiguous_questions(self):
        """Test questions that could be multiple categories."""
        # This could be data or strategy
        ambiguous = "How can I improve my inventory management?"
        result = self.classifier.classify(ambiguous)
        # Should classify as one category with reasonable confidence
        assert result.category in ["data_query", "strategy_query"]
        assert result.confidence > 0.3

if __name__ == "__main__":
    pytest.main([__file__])
