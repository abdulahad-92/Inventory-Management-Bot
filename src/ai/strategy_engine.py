"""
Strategy Engine Module

This module handles strategy query processing using business templates
and Ollama integration for generating business recommendations.
"""

from typing import Dict, List, Optional, Any, Tuple
import logging
import pandas as pd
import json
from datetime import datetime, timedelta
from dataclasses import dataclass

from .ollama_client import OllamaClient
from ..core.business_context import BusinessContextManager, StoreContext

logger = logging.getLogger(__name__)

@dataclass
class StrategyRequest:
    """Strategy request data structure."""
    question: str
    template_name: str
    store_context: StoreContext
    inventory_data: pd.DataFrame
    additional_context: Dict[str, Any]

@dataclass
class StrategyResponse:
    """Strategy response data structure."""
    response: str
    template_used: str
    confidence: float
    variables_used: List[str]
    generated_at: str
    processing_time_ms: int

class StrategyEngine:
    """
    Handles strategy query processing using business templates and Ollama.
    
    Processes business strategy questions by combining templates with
    store data and generating contextual recommendations.
    """
    
    def __init__(self, ollama_client: OllamaClient = None):
        """
        Initialize the strategy engine.
        
        Args:
            ollama_client: Ollama client instance
        """
        self.ollama_client = ollama_client or OllamaClient()
        self.business_context = BusinessContextManager()
        
        # Strategy processing settings
        self.max_tokens = 2000
        self.temperature = 0.7
        self.top_p = 0.9
        
        # Performance tracking
        self.processed_requests = 0
        self.total_processing_time = 0
        self.template_usage = {}
    
    def process_strategy_query(self, question: str, template_name: str,
                             strategy_context: str, inventory_data: pd.DataFrame = None) -> str:
        """
        Process a strategy query using the specified template.
        
        Args:
            question: User's strategy question
            template_name: Name of the business template to use
            strategy_context: Business context string
            inventory_data: Optional inventory data for analysis
            
        Returns:
            Generated strategy response
        """
        start_time = datetime.now()
        
        try:
            # Create strategy request
            request = StrategyRequest(
                question=question,
                template_name=template_name,
                store_context=None,  # Will be extracted from context
                inventory_data=inventory_data or pd.DataFrame(),
                additional_context={}
            )
            
            # Process the strategy
            response = self._process_strategy_request(request, strategy_context)
            
            # Update performance tracking
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            self.processed_requests += 1
            self.total_processing_time += processing_time
            self.template_usage[template_name] = self.template_usage.get(template_name, 0) + 1
            
            logger.info(f"Strategy query processed in {processing_time:.2f}ms using {template_name}")
            return response
            
        except Exception as e:
            logger.error(f"Error processing strategy query: {e}")
            return f"Error processing strategy query: {str(e)}"
    
    def _process_strategy_request(self, request: StrategyRequest, 
                                strategy_context: str) -> str:
        """Process a strategy request using templates and Ollama."""
        try:
            # Get the business template
            template = self.business_context.get_template(request.template_name)
            if not template:
                return f"Template '{request.template_name}' not found."
            
            # Generate template variables from inventory data
            variables = self._generate_template_variables(
                request.template_name, 
                request.inventory_data,
                request.question
            )
            
            # Process the template with variables
            template_response = self.business_context.process_template(
                request.template_name, 
                variables
            )
            
            # If Ollama is available, enhance the response
            if self.ollama_client.is_available():
                enhanced_response = self._enhance_with_ollama(
                    request.question,
                    template_response,
                    strategy_context,
                    variables
                )
                return enhanced_response
            else:
                # Return template response if Ollama is not available
                return template_response
                
        except Exception as e:
            logger.error(f"Error processing strategy request: {e}")
            return f"Error processing strategy: {str(e)}"
    
    def _generate_template_variables(self, template_name: str, 
                                   inventory_data: pd.DataFrame,
                                   question: str) -> Dict[str, Any]:
        """
        Generate template variables from inventory data and question.
        
        Args:
            template_name: Name of the template
            inventory_data: Inventory DataFrame
            question: User's question
            
        Returns:
            Dictionary of template variables
        """
        variables = {}
        
        try:
            if inventory_data.empty:
                return self._get_default_variables(template_name)
            
            # Common variables for all templates
            variables.update(self._get_common_variables(inventory_data))
            
            # Template-specific variables
            if template_name == "profit_maximization":
                variables.update(self._get_profit_maximization_variables(inventory_data))
            elif template_name == "supplier_negotiation":
                variables.update(self._get_supplier_negotiation_variables(inventory_data))
            elif template_name == "holiday_planning":
                variables.update(self._get_holiday_planning_variables(inventory_data))
            
            return variables
            
        except Exception as e:
            logger.error(f"Error generating template variables: {e}")
            return self._get_default_variables(template_name)
    
    def _get_common_variables(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get common variables for all templates."""
        variables = {}
        
        try:
            # Basic inventory stats
            variables['total_items'] = len(df)
            variables['total_value'] = df['Price'].sum() if 'Price' in df.columns else 0
            
            # Category information
            if 'Category' in df.columns:
                category_counts = df['Category'].value_counts()
                variables['top_category'] = category_counts.index[0] if not category_counts.empty else 'Unknown'
                variables['category_count'] = len(category_counts)
            
            # Price information
            if 'Price' in df.columns:
                variables['avg_price'] = df['Price'].mean()
                variables['min_price'] = df['Price'].min()
                variables['max_price'] = df['Price'].max()
            
            # Quantity information
            if 'Quantity' in df.columns:
                variables['total_quantity'] = df['Quantity'].sum()
                variables['avg_quantity'] = df['Quantity'].mean()
            
            return variables
            
        except Exception as e:
            logger.error(f"Error getting common variables: {e}")
            return {}
    
    def _get_profit_maximization_variables(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get variables specific to profit maximization template."""
        variables = {}
        
        try:
            # Profit margin analysis
            if 'Price' in df.columns and 'Cost_Price' in df.columns:
                df['Profit_Margin'] = ((df['Price'] - df['Cost_Price']) / df['Price'] * 100)
                variables['avg_profit_margin'] = df['Profit_Margin'].mean()
                
                # High margin items
                high_margin = df.nlargest(3, 'Profit_Margin')
                if not high_margin.empty:
                    variables['top_margin'] = high_margin['Profit_Margin'].iloc[0]
                    variables['high_margin_item'] = high_margin['Item_Name'].iloc[0]
                    variables['top_item'] = high_margin['Item_Name'].iloc[0]
                
                # Low margin items
                low_margin = df.nsmallest(3, 'Profit_Margin')
                if not low_margin.empty:
                    variables['low_margin_item'] = low_margin['Item_Name'].iloc[0]
                    variables['lowest_margin'] = low_margin['Profit_Margin'].iloc[0]
            
            # Sales performance
            if 'Sales_Last_Week' in df.columns:
                top_sellers = df.nlargest(3, 'Sales_Last_Week')
                if not top_sellers.empty:
                    variables['top_seller'] = top_sellers['Item_Name'].iloc[0]
                    variables['top_sales'] = top_sellers['Sales_Last_Week'].iloc[0]
            
            # Bundle suggestions
            if 'Category' in df.columns and 'Price' in df.columns:
                category_avg_price = df.groupby('Category')['Price'].mean()
                if not category_avg_price.empty:
                    variables['top_category'] = category_avg_price.idxmax()
                    variables['top_category_avg_price'] = category_avg_price.max()
            
            # Projected values (simplified calculations)
            variables['bundle_price'] = variables.get('avg_price', 100) * 1.8
            variables['bundle_margin'] = 45.0
            variables['current_margin'] = variables.get('avg_profit_margin', 25.0)
            variables['projected_lift'] = 15.0
            variables['projected_revenue_increase'] = 12.0
            variables['projected_margin_improvement'] = 8.0
            
            return variables
            
        except Exception as e:
            logger.error(f"Error getting profit maximization variables: {e}")
            return {}
    
    def _get_supplier_negotiation_variables(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get variables specific to supplier negotiation template."""
        variables = {}
        
        try:
            # Supplier analysis
            if 'Supplier' in df.columns:
                supplier_counts = df['Supplier'].value_counts()
                if not supplier_counts.empty:
                    variables['supplier_name'] = supplier_counts.index[0]
                    supplier_df = df[df['Supplier'] == variables['supplier_name']]
                    variables['total_spend'] = supplier_df['Price'].sum() if 'Price' in supplier_df.columns else 0
                    variables['avg_order_size'] = supplier_df['Price'].mean() if 'Price' in supplier_df.columns else 0
            
            # Category analysis
            if 'Category' in df.columns and 'Price' in df.columns:
                category_spend = df.groupby('Category')['Price'].sum()
                if not category_spend.empty:
                    variables['category'] = category_spend.idxmax()
                    variables['category_spend'] = category_spend.max()
            
            # Negotiation parameters
            variables['discount_pct'] = 5.0
            variables['volume_threshold'] = variables.get('avg_order_size', 1000) * 1.5
            variables['annual_savings'] = variables.get('total_spend', 10000) * 0.05
            variables['current_terms'] = "Net 30"
            variables['new_terms'] = "Net 45"
            variables['cash_flow_benefit'] = variables.get('total_spend', 10000) * 0.1
            variables['exclusivity_percentage'] = 60.0
            variables['exclusive_benefits'] = "Priority shipping and 2% additional discount"
            variables['current_defect_rate'] = 2.5
            variables['target_defect_rate'] = 1.0
            variables['quality_measures'] = "Regular quality audits and feedback sessions"
            variables['leverage_points'] = "Consistent high-volume orders and long-term partnership"
            variables['value_propositions'] = "Reliable payment history and growth potential"
            variables['supplier_concerns'] = "Price pressure and delivery reliability"
            variables['total_savings'] = variables.get('annual_savings', 500) + variables.get('cash_flow_benefit', 1000)
            
            return variables
            
        except Exception as e:
            logger.error(f"Error getting supplier negotiation variables: {e}")
            return {}
    
    def _get_holiday_planning_variables(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get variables specific to holiday planning template."""
        variables = {}
        
        try:
            # Holiday context
            current_month = datetime.now().month
            if current_month in [11, 12]:  # November, December
                variables['holiday_name'] = "Christmas"
            elif current_month == 2:  # February
                variables['holiday_name'] = "Valentine's Day"
            elif current_month == 10:  # October
                variables['holiday_name'] = "Halloween"
            else:
                variables['holiday_name'] = "Holiday Season"
            
            # Category analysis
            if 'Category' in df.columns and 'Quantity' in df.columns:
                category_quantities = df.groupby('Category')['Quantity'].sum()
                if not category_quantities.empty:
                    variables['top_category'] = category_quantities.idxmax()
                    variables['current_stock'] = category_quantities.max()
            
            # Price analysis
            if 'Price' in df.columns:
                variables['avg_price'] = df['Price'].mean()
                variables['price_range'] = f"${df['Price'].min():.2f} - ${df['Price'].max():.2f}"
            
            # Holiday planning parameters
            variables['industry_growth'] = 8.5
            variables['sales_multiplier'] = 2.5
            variables['peak_period'] = "December 15-25"
            variables['key_trends'] = "Online shopping, gift bundles, sustainable products"
            variables['stock_increase'] = 50.0
            variables['target_margin'] = 40.0
            variables['holiday_item_1'] = "Gift Sets"
            variables['holiday_stock_1'] = int(variables.get('current_stock', 100) * 0.3)
            variables['holiday_price_1'] = variables.get('avg_price', 50) * 1.2
            variables['holiday_item_2'] = "Seasonal Decorations"
            variables['holiday_stock_2'] = int(variables.get('current_stock', 100) * 0.2)
            variables['holiday_price_2'] = variables.get('avg_price', 50) * 0.8
            variables['bundle_count'] = 5
            variables['bundle_1'] = "Family Gift Bundle"
            variables['bundle_1_price'] = variables.get('avg_price', 50) * 2.5
            variables['bundle_1_margin'] = 45.0
            variables['bundle_2'] = "Premium Gift Bundle"
            variables['bundle_2_price'] = variables.get('avg_price', 50) * 4.0
            variables['bundle_2_margin'] = 50.0
            variables['launch_date'] = "November 1st"
            variables['promotion_type'] = "Social media campaigns and email marketing"
            variables['discount_strategy'] = "Early bird 20% off, bundle discounts"
            variables['social_media_plan'] = "Instagram, Facebook, TikTok campaigns"
            variables['staff_increase'] = 30.0
            variables['extended_hours'] = "9 AM - 9 PM"
            variables['delivery_capacity'] = 200
            variables['projected_revenue'] = variables.get('total_value', 10000) * 2.5
            variables['projected_margin'] = 42.0
            variables['projected_roi'] = 180.0
            variables['backup_suppliers'] = "2-3 alternative suppliers identified"
            variables['return_policy'] = "Extended 30-day return policy"
            variables['inventory_insurance'] = "Increased coverage for holiday inventory"
            
            return variables
            
        except Exception as e:
            logger.error(f"Error getting holiday planning variables: {e}")
            return {}
    
    def _get_default_variables(self, template_name: str) -> Dict[str, Any]:
        """Get default variables when no inventory data is available."""
        defaults = {
            "profit_maximization": {
                "top_category": "Electronics",
                "top_margin": 35.0,
                "avg_profit_margin": 25.0,
                "bundle_price": 150.0,
                "bundle_margin": 45.0,
                "projected_lift": 15.0
            },
            "supplier_negotiation": {
                "supplier_name": "Main Supplier",
                "total_spend": 50000.0,
                "discount_pct": 5.0,
                "annual_savings": 2500.0
            },
            "holiday_planning": {
                "holiday_name": "Holiday Season",
                "top_category": "Gifts",
                "current_stock": 100,
                "sales_multiplier": 2.5
            }
        }
        
        return defaults.get(template_name, {})
    
    def _enhance_with_ollama(self, question: str, template_response: str,
                           strategy_context: str, variables: Dict[str, Any]) -> str:
        """
        Enhance template response using Ollama.
        
        Args:
            question: Original user question
            template_response: Response from template
            strategy_context: Business context
            variables: Template variables used
            
        Returns:
            Enhanced response from Ollama
        """
        try:
            # Create enhanced prompt
            prompt = f"""
{strategy_context}

Template Response:
{template_response}

User Question: {question}

Please enhance the template response above to directly address the user's question. 
Make it more specific, actionable, and personalized based on the context provided.
Focus on practical implementation steps and measurable outcomes.
Keep the response professional and data-driven.
            """
            
            # Generate enhanced response
            response = self.ollama_client.generate_text(
                prompt=prompt,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                top_p=self.top_p
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error enhancing with Ollama: {e}")
            return template_response  # Return template response as fallback
    
    def get_available_templates(self) -> List[str]:
        """Get list of available strategy templates."""
        return self.business_context.get_available_templates()
    
    def get_template_variables(self, template_name: str) -> List[str]:
        """Get required variables for a template."""
        return self.business_context.get_template_variables(template_name)
    
    def get_engine_stats(self) -> Dict[str, Any]:
        """Get strategy engine statistics."""
        return {
            "processed_requests": self.processed_requests,
            "total_processing_time_ms": self.total_processing_time,
            "average_processing_time_ms": self.total_processing_time / max(self.processed_requests, 1),
            "template_usage": self.template_usage,
            "available_templates": len(self.get_available_templates()),
            "ollama_available": self.ollama_client.is_available()
        }
    
    def set_ollama_client(self, ollama_client: OllamaClient):
        """Set a new Ollama client."""
        self.ollama_client = ollama_client
        logger.info("Ollama client updated")
    
    def reset_stats(self):
        """Reset performance statistics."""
        self.processed_requests = 0
        self.total_processing_time = 0
        self.template_usage = {}
        logger.info("Strategy engine statistics reset")
