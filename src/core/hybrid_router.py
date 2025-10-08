"""
Hybrid Router Module

This module routes user questions to appropriate handlers based on classification.
It coordinates between RAG for data queries and strategy engines for business questions.
"""

from typing import Dict, Any, Optional, Tuple
import logging
from dataclasses import dataclass
from enum import Enum

from .question_classifier import QuestionClassifier, ClassificationResult
from .business_context import BusinessContextManager, StoreContext

logger = logging.getLogger(__name__)

class RouteType(Enum):
    """Types of routing destinations."""
    DATA_QUERY = "data_query"
    STRATEGY_QUERY = "strategy_query"
    GENERAL = "general"
    FALLBACK = "fallback"

@dataclass
class RouteResult:
    """Result of question routing."""
    route_type: RouteType
    confidence: float
    handler: str
    context: Dict[str, Any]
    reasoning: str

class HybridRouter:
    """
    Routes user questions to appropriate handlers based on classification.
    
    Coordinates between different AI systems:
    - RAG for data queries
    - Strategy engine for business questions
    - General conversation handler
    """
    
    def __init__(self, 
                 rag_handler=None, 
                 strategy_engine=None, 
                 general_handler=None):
        """
        Initialize the hybrid router.
        
        Args:
            rag_handler: Handler for data queries
            strategy_engine: Handler for strategy queries
            general_handler: Handler for general conversation
        """
        self.classifier = QuestionClassifier()
        self.business_context = BusinessContextManager()
        self.rag_handler = rag_handler
        self.strategy_engine = strategy_engine
        self.general_handler = general_handler
        
        # Fallback responses for different categories
        self.fallback_responses = {
            RouteType.DATA_QUERY: "I'd be happy to help with inventory data questions! Please make sure your data is loaded and try asking about stock levels, sales, or product information.",
            RouteType.STRATEGY_QUERY: "I can provide business strategy recommendations! Try asking about profit optimization, supplier negotiation, or holiday planning.",
            RouteType.GENERAL: "Hello! I'm your inventory management assistant. I can help with data analysis, business strategy, or general questions about your store.",
            RouteType.FALLBACK: "I'm here to help with your inventory management needs. You can ask about stock levels, business strategy, or general questions."
        }
    
    def route_question(self, question: str, store_data: Dict[str, Any]) -> RouteResult:
        """
        Route a user question to the appropriate handler.
        
        Args:
            question: User's input question
            store_data: Store inventory data and context
            
        Returns:
            RouteResult with routing information and context
        """
        try:
            # Classify the question
            classification = self.classifier.classify(question)
            
            # Generate store context
            store_context = self.business_context.get_store_context(store_data)
            
            # Route based on classification
            if classification.category == "data_query":
                return self._route_data_query(question, classification, store_context, store_data)
            elif classification.category == "strategy_query":
                return self._route_strategy_query(question, classification, store_context, store_data)
            else:  # general
                return self._route_general_query(question, classification, store_context)
                
        except Exception as e:
            logger.error(f"Error routing question: {e}")
            return self._create_fallback_result(question, str(e))
    
    def _route_data_query(self, question: str, classification: ClassificationResult, 
                         store_context: StoreContext, store_data: Dict[str, Any]) -> RouteResult:
        """Route data-related questions to RAG handler."""
        context = {
            "question": question,
            "store_context": store_context,
            "inventory_data": store_data.get('inventory_df'),
            "classification": classification,
            "keywords": classification.keywords,
            "confidence": classification.confidence
        }
        
        # Check if RAG handler is available
        if self.rag_handler is None:
            return RouteResult(
                route_type=RouteType.DATA_QUERY,
                confidence=0.0,
                handler="fallback",
                context=context,
                reasoning="RAG handler not available, using fallback"
            )
        
        return RouteResult(
            route_type=RouteType.DATA_QUERY,
            confidence=classification.confidence,
            handler="rag",
            context=context,
            reasoning=f"Data query routed to RAG handler (confidence: {classification.confidence:.2f})"
        )
    
    def _route_strategy_query(self, question: str, classification: ClassificationResult,
                            store_context: StoreContext, store_data: Dict[str, Any]) -> RouteResult:
        """Route strategy-related questions to strategy engine."""
        # Determine which template to use based on keywords
        template_name = self._select_strategy_template(question, classification.keywords)
        
        context = {
            "question": question,
            "store_context": store_context,
            "inventory_data": store_data.get('inventory_df'),
            "classification": classification,
            "template_name": template_name,
            "strategy_context": self.business_context.generate_strategy_context(question, store_context),
            "keywords": classification.keywords,
            "confidence": classification.confidence
        }
        
        # Check if strategy engine is available
        if self.strategy_engine is None:
            return RouteResult(
                route_type=RouteType.STRATEGY_QUERY,
                confidence=0.0,
                handler="fallback",
                context=context,
                reasoning="Strategy engine not available, using fallback"
            )
        
        return RouteResult(
            route_type=RouteType.STRATEGY_QUERY,
            confidence=classification.confidence,
            handler="strategy",
            context=context,
            reasoning=f"Strategy query routed to strategy engine using {template_name} template"
        )
    
    def _route_general_query(self, question: str, classification: ClassificationResult,
                           store_context: StoreContext) -> RouteResult:
        """Route general conversation questions."""
        context = {
            "question": question,
            "store_context": store_context,
            "classification": classification,
            "keywords": classification.keywords,
            "confidence": classification.confidence
        }
        
        return RouteResult(
            route_type=RouteType.GENERAL,
            confidence=classification.confidence,
            handler="general",
            context=context,
            reasoning=f"General query routed to conversation handler"
        )
    
    def _select_strategy_template(self, question: str, keywords: List[str]) -> str:
        """
        Select the most appropriate strategy template based on question and keywords.
        
        Args:
            question: User's question
            keywords: Extracted keywords from classification
            
        Returns:
            Name of the selected template
        """
        question_lower = question.lower()
        
        # Profit/margin related keywords
        profit_keywords = ['profit', 'margin', 'revenue', 'earnings', 'optimize', 'maximize']
        if any(keyword in question_lower for keyword in profit_keywords):
            return "profit_maximization"
        
        # Supplier/negotiation related keywords
        supplier_keywords = ['supplier', 'vendor', 'negotiate', 'deal', 'contract', 'discount']
        if any(keyword in question_lower for keyword in supplier_keywords):
            return "supplier_negotiation"
        
        # Holiday/seasonal related keywords
        holiday_keywords = ['holiday', 'season', 'christmas', 'thanksgiving', 'valentine', 'promotion']
        if any(keyword in question_lower for keyword in holiday_keywords):
            return "holiday_planning"
        
        # Default to profit maximization for general strategy questions
        return "profit_maximization"
    
    def _create_fallback_result(self, question: str, error: str) -> RouteResult:
        """Create a fallback result when routing fails."""
        return RouteResult(
            route_type=RouteType.FALLBACK,
            confidence=0.0,
            handler="fallback",
            context={"question": question, "error": error},
            reasoning=f"Routing failed: {error}"
        )
    
    def process_question(self, question: str, store_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a user question through the hybrid routing system.
        
        Args:
            question: User's input question
            store_data: Store inventory data and context
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            # Route the question
            route_result = self.route_question(question, store_data)
            
            # Process based on route type
            if route_result.route_type == RouteType.DATA_QUERY:
                return self._process_data_query(route_result)
            elif route_result.route_type == RouteType.STRATEGY_QUERY:
                return self._process_strategy_query(route_result)
            elif route_result.route_type == RouteType.GENERAL:
                return self._process_general_query(route_result)
            else:
                return self._process_fallback(route_result)
                
        except Exception as e:
            logger.error(f"Error processing question: {e}")
            return {
                "response": "I apologize, but I encountered an error processing your question. Please try again.",
                "route_type": "error",
                "confidence": 0.0,
                "error": str(e)
            }
    
    def _process_data_query(self, route_result: RouteResult) -> Dict[str, Any]:
        """Process data query through RAG handler."""
        if self.rag_handler is None:
            return {
                "response": self.fallback_responses[RouteType.DATA_QUERY],
                "route_type": "data_query",
                "confidence": 0.0,
                "handler": "fallback"
            }
        
        try:
            # Process with RAG handler
            response = self.rag_handler.process_query(
                route_result.context["question"],
                route_result.context["inventory_data"]
            )
            
            return {
                "response": response,
                "route_type": "data_query",
                "confidence": route_result.confidence,
                "handler": "rag",
                "keywords": route_result.context["keywords"]
            }
        except Exception as e:
            logger.error(f"Error processing data query: {e}")
            return {
                "response": self.fallback_responses[RouteType.DATA_QUERY],
                "route_type": "data_query",
                "confidence": 0.0,
                "handler": "fallback",
                "error": str(e)
            }
    
    def _process_strategy_query(self, route_result: RouteResult) -> Dict[str, Any]:
        """Process strategy query through strategy engine."""
        if self.strategy_engine is None:
            return {
                "response": self.fallback_responses[RouteType.STRATEGY_QUERY],
                "route_type": "strategy_query",
                "confidence": 0.0,
                "handler": "fallback"
            }
        
        try:
            # Process with strategy engine
            response = self.strategy_engine.process_strategy_query(
                route_result.context["question"],
                route_result.context["template_name"],
                route_result.context["strategy_context"],
                route_result.context["inventory_data"]
            )
            
            return {
                "response": response,
                "route_type": "strategy_query",
                "confidence": route_result.confidence,
                "handler": "strategy",
                "template": route_result.context["template_name"],
                "keywords": route_result.context["keywords"]
            }
        except Exception as e:
            logger.error(f"Error processing strategy query: {e}")
            return {
                "response": self.fallback_responses[RouteType.STRATEGY_QUERY],
                "route_type": "strategy_query",
                "confidence": 0.0,
                "handler": "fallback",
                "error": str(e)
            }
    
    def _process_general_query(self, route_result: RouteResult) -> Dict[str, Any]:
        """Process general conversation query."""
        if self.general_handler is None:
            return {
                "response": self.fallback_responses[RouteType.GENERAL],
                "route_type": "general",
                "confidence": route_result.confidence,
                "handler": "fallback"
            }
        
        try:
            # Process with general handler
            response = self.general_handler.process_general_query(
                route_result.context["question"],
                route_result.context["store_context"]
            )
            
            return {
                "response": response,
                "route_type": "general",
                "confidence": route_result.confidence,
                "handler": "general"
            }
        except Exception as e:
            logger.error(f"Error processing general query: {e}")
            return {
                "response": self.fallback_responses[RouteType.GENERAL],
                "route_type": "general",
                "confidence": 0.0,
                "handler": "fallback",
                "error": str(e)
            }
    
    def _process_fallback(self, route_result: RouteResult) -> Dict[str, Any]:
        """Process fallback response."""
        return {
            "response": self.fallback_responses[RouteType.FALLBACK],
            "route_type": "fallback",
            "confidence": 0.0,
            "handler": "fallback",
            "error": route_result.context.get("error", "Unknown error")
        }
    
    def set_handlers(self, rag_handler=None, strategy_engine=None, general_handler=None):
        """
        Set the handlers for different query types.
        
        Args:
            rag_handler: Handler for data queries
            strategy_engine: Handler for strategy queries
            general_handler: Handler for general conversation
        """
        if rag_handler is not None:
            self.rag_handler = rag_handler
        if strategy_engine is not None:
            self.strategy_engine = strategy_engine
        if general_handler is not None:
            self.general_handler = general_handler
        
        logger.info("Handlers updated")
    
    def get_routing_stats(self) -> Dict[str, Any]:
        """Get statistics about routing performance."""
        return {
            "available_handlers": {
                "rag": self.rag_handler is not None,
                "strategy": self.strategy_engine is not None,
                "general": self.general_handler is not None
            },
            "classifier_stats": self.classifier.get_classification_stats(),
            "templates_available": len(self.business_context.get_available_templates())
        }
    
    def update_fallback_response(self, route_type: RouteType, response: str):
        """
        Update fallback response for a specific route type.
        
        Args:
            route_type: Type of route to update
            response: New fallback response
        """
        self.fallback_responses[route_type] = response
        logger.info(f"Updated fallback response for {route_type}")
