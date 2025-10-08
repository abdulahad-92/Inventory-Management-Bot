"""
Question Classifier Module

This module handles the classification of user questions into different categories:
- data_query: Questions about inventory data, stock levels, prices, etc.
- strategy_query: Questions about business strategy, profit optimization, etc.
- general: General conversation and greetings
"""

from typing import Dict, List, Tuple, Optional
import re
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class ClassificationResult:
    """Result of question classification"""
    category: str
    confidence: float
    keywords: List[str]
    reasoning: str

class QuestionClassifier:
    """
    Classifies user questions into data, strategy, or general categories.
    
    Uses keyword matching, pattern recognition, and confidence scoring
    to determine the most appropriate category for each question.
    """
    
    def __init__(self):
        """Initialize the question classifier with keyword sets and patterns."""
        # Data-related keywords (inventory, stock, sales, etc.)
        self.data_keywords = {
            'inventory': ['stock', 'inventory', 'quantity', 'items', 'products', 'goods'],
            'sales': ['sales', 'sold', 'revenue', 'income', 'earnings', 'transactions'],
            'pricing': ['price', 'cost', 'value', 'amount', 'dollar', 'money', 'expensive', 'cheap'],
            'categories': ['category', 'type', 'brand', 'electronics', 'clothing', 'appliances'],
            'suppliers': ['supplier', 'vendor', 'manufacturer', 'distributor'],
            'analytics': ['report', 'analysis', 'data', 'statistics', 'metrics', 'chart', 'graph'],
            'alerts': ['alert', 'warning', 'low', 'out', 'overdue', 'expired', 'urgent'],
            'location': ['shelf', 'warehouse', 'store', 'location', 'position', 'placement']
        }
        
        # Strategy-related keywords (business strategy, optimization, etc.)
        self.strategy_keywords = {
            'optimization': ['optimize', 'improve', 'increase', 'boost', 'enhance', 'maximize'],
            'strategy': ['strategy', 'plan', 'approach', 'method', 'tactic', 'technique'],
            'profit': ['profit', 'margin', 'revenue', 'earnings', 'income', 'return'],
            'marketing': ['marketing', 'promotion', 'advertising', 'campaign', 'branding'],
            'negotiation': ['negotiate', 'bargain', 'deal', 'discount', 'contract', 'agreement'],
            'planning': ['plan', 'prepare', 'forecast', 'predict', 'project', 'schedule'],
            'competition': ['competitor', 'competition', 'market', 'industry', 'trends'],
            'growth': ['grow', 'expand', 'scale', 'develop', 'build', 'invest']
        }
        
        # General conversation keywords
        self.general_keywords = {
            'greetings': ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening'],
            'thanks': ['thank', 'thanks', 'appreciate', 'grateful'],
            'help': ['help', 'assist', 'support', 'guide', 'explain'],
            'status': ['status', 'how are you', 'what can you do', 'capabilities']
        }
        
        # Question patterns for better classification
        self.question_patterns = {
            'data_query': [
                r'what.*(?:stock|inventory|quantity)',
                r'how many.*(?:items|products)',
                r'what.*(?:price|cost)',
                r'which.*(?:category|type)',
                r'when.*(?:last.*sale|restock)',
                r'show.*(?:data|report|analysis)',
                r'list.*(?:items|products|categories)'
            ],
            'strategy_query': [
                r'how.*(?:increase|improve|optimize)',
                r'what.*(?:strategy|plan|approach)',
                r'how.*(?:profit|margin|revenue)',
                r'what.*(?:marketing|promotion)',
                r'how.*(?:negotiate|deal)',
                r'what.*(?:recommend|suggest)',
                r'how.*(?:grow|expand|scale)'
            ],
            'general': [
                r'^(?:hello|hi|hey)',
                r'^(?:thank|thanks)',
                r'^(?:help|assist)',
                r'^(?:what.*can.*you.*do)'
            ]
        }
    
    def classify(self, question: str) -> ClassificationResult:
        """
        Classify a user question into data, strategy, or general category.
        
        Args:
            question: The user's input question
            
        Returns:
            ClassificationResult with category, confidence, keywords, and reasoning
        """
        if not question or not question.strip():
            return ClassificationResult(
                category="general",
                confidence=0.0,
                keywords=[],
                reasoning="Empty or whitespace-only input"
            )
        
        # Normalize the question
        normalized_question = question.lower().strip()
        
        # Check for pattern matches first (higher confidence)
        pattern_result = self._classify_by_patterns(normalized_question)
        if pattern_result.confidence > 0.7:
            return pattern_result
        
        # Fall back to keyword matching
        keyword_result = self._classify_by_keywords(normalized_question)
        
        # Combine results if both methods agree
        if pattern_result.category == keyword_result.category:
            combined_confidence = min(0.95, (pattern_result.confidence + keyword_result.confidence) / 2)
            return ClassificationResult(
                category=pattern_result.category,
                confidence=combined_confidence,
                keywords=list(set(pattern_result.keywords + keyword_result.keywords)),
                reasoning=f"Pattern and keyword agreement: {pattern_result.reasoning}"
            )
        
        # Return the result with higher confidence
        return pattern_result if pattern_result.confidence > keyword_result.confidence else keyword_result
    
    def _classify_by_patterns(self, question: str) -> ClassificationResult:
        """Classify question using regex patterns."""
        for category, patterns in self.question_patterns.items():
            for pattern in patterns:
                if re.search(pattern, question, re.IGNORECASE):
                    return ClassificationResult(
                        category=category,
                        confidence=0.8,
                        keywords=self._extract_keywords(question, category),
                        reasoning=f"Matched pattern: {pattern}"
                    )
        
        return ClassificationResult(
            category="general",
            confidence=0.3,
            keywords=[],
            reasoning="No pattern matches found"
        )
    
    def _classify_by_keywords(self, question: str) -> ClassificationResult:
        """Classify question using keyword matching."""
        data_score = 0
        strategy_score = 0
        general_score = 0
        
        data_keywords_found = []
        strategy_keywords_found = []
        general_keywords_found = []
        
        # Score data keywords
        for category, keywords in self.data_keywords.items():
            for keyword in keywords:
                if keyword in question:
                    data_score += 1
                    data_keywords_found.append(keyword)
        
        # Score strategy keywords
        for category, keywords in self.strategy_keywords.items():
            for keyword in keywords:
                if keyword in question:
                    strategy_score += 1
                    strategy_keywords_found.append(keyword)
        
        # Score general keywords
        for category, keywords in self.general_keywords.items():
            for keyword in keywords:
                if keyword in question:
                    general_score += 1
                    general_keywords_found.append(keyword)
        
        # Determine category based on scores
        max_score = max(data_score, strategy_score, general_score)
        
        if max_score == 0:
            return ClassificationResult(
                category="general",
                confidence=0.1,
                keywords=[],
                reasoning="No keywords found, defaulting to general"
            )
        
        if data_score == max_score:
            confidence = min(0.9, 0.3 + (data_score * 0.1))
            return ClassificationResult(
                category="data_query",
                confidence=confidence,
                keywords=data_keywords_found,
                reasoning=f"Data keywords found: {data_keywords_found}"
            )
        elif strategy_score == max_score:
            confidence = min(0.9, 0.3 + (strategy_score * 0.1))
            return ClassificationResult(
                category="strategy_query",
                confidence=confidence,
                keywords=strategy_keywords_found,
                reasoning=f"Strategy keywords found: {strategy_keywords_found}"
            )
        else:
            confidence = min(0.9, 0.3 + (general_score * 0.1))
            return ClassificationResult(
                category="general",
                confidence=confidence,
                keywords=general_keywords_found,
                reasoning=f"General keywords found: {general_keywords_found}"
            )
    
    def _extract_keywords(self, question: str, category: str) -> List[str]:
        """Extract relevant keywords from the question."""
        keywords = []
        
        if category == "data_query":
            for category_keywords in self.data_keywords.values():
                for keyword in category_keywords:
                    if keyword in question:
                        keywords.append(keyword)
        elif category == "strategy_query":
            for category_keywords in self.strategy_keywords.values():
                for keyword in category_keywords:
                    if keyword in question:
                        keywords.append(keyword)
        else:  # general
            for category_keywords in self.general_keywords.values():
                for keyword in category_keywords:
                    if keyword in question:
                        keywords.append(keyword)
        
        return list(set(keywords))  # Remove duplicates
    
    def get_classification_stats(self) -> Dict[str, int]:
        """Get statistics about keyword counts for each category."""
        return {
            "data_keywords": sum(len(keywords) for keywords in self.data_keywords.values()),
            "strategy_keywords": sum(len(keywords) for keywords in self.strategy_keywords.values()),
            "general_keywords": sum(len(keywords) for keywords in self.general_keywords.values()),
            "total_patterns": sum(len(patterns) for patterns in self.question_patterns.values())
        }
    
    def add_custom_keywords(self, category: str, keywords: List[str]) -> None:
        """
        Add custom keywords to a specific category.
        
        Args:
            category: The category to add keywords to ('data', 'strategy', 'general')
            keywords: List of keywords to add
        """
        if category == "data":
            self.data_keywords['custom'] = keywords
        elif category == "strategy":
            self.strategy_keywords['custom'] = keywords
        elif category == "general":
            self.general_keywords['custom'] = keywords
        else:
            logger.warning(f"Unknown category: {category}")
    
    def is_data_question(self, question: str) -> bool:
        """Quick check if question is data-related."""
        result = self.classify(question)
        return result.category == "data_query" and result.confidence > 0.5
    
    def is_strategy_question(self, question: str) -> bool:
        """Quick check if question is strategy-related."""
        result = self.classify(question)
        return result.category == "strategy_query" and result.confidence > 0.5
    
    def is_general_question(self, question: str) -> bool:
        """Quick check if question is general conversation."""
        result = self.classify(question)
        return result.category == "general" and result.confidence > 0.5
