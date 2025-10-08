"""
Business Context Manager Module

This module manages business context and templates for strategy queries.
It provides dynamic context generation based on store data and business templates.
"""

from typing import Dict, List, Optional, Any
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

@dataclass
class StoreContext:
    """Store-specific context information."""
    store_id: str
    store_name: str
    store_type: str
    categories: List[str]
    current_month: str
    profit_margin_target: float
    low_stock_threshold: int
    total_items: int
    top_category: str
    top_margin_category: str
    avg_profit_margin: float

@dataclass
class BusinessTemplate:
    """Business template for strategy responses."""
    name: str
    template: str
    variables: List[str]
    description: str

class BusinessContextManager:
    """
    Manages business context and templates for strategy queries.
    
    Provides dynamic context generation, template processing,
    and business intelligence for strategy recommendations.
    """
    
    def __init__(self):
        """Initialize the business context manager."""
        self.templates = self._initialize_templates()
        self.base_context = self._initialize_base_context()
    
    def _initialize_templates(self) -> Dict[str, BusinessTemplate]:
        """Initialize business templates."""
        return {
            "profit_maximization": BusinessTemplate(
                name="Profit Maximization",
                template="""
Based on your {top_category} category ({top_margin}% margin), consider these strategies:

1. **Bundle Strategy**: Bundle {top_item} with {complementary_item} for ${bundle_price} 
   (Projected {bundle_margin}% margin vs current {current_margin}%)

2. **Pricing Optimization**: 
   - Increase {high_margin_item} price by {price_increase}% (current margin: {current_margin}%)
   - Discount {low_margin_item} by {discount}% to boost volume

3. **Inventory Focus**:
   - Stock more {top_category} items (current: {current_stock} units)
   - Reduce {low_performing_category} inventory by {reduction}%

4. **Cross-selling**: Promote {top_item} with {complementary_item} 
   to increase average order value by {projected_lift}%

**Expected Impact**: {projected_revenue_increase}% revenue increase, 
{projected_margin_improvement}% margin improvement
                """,
                variables=[
                    "top_category", "top_margin", "top_item", "complementary_item",
                    "bundle_price", "bundle_margin", "current_margin", "high_margin_item",
                    "price_increase", "low_margin_item", "discount", "current_stock",
                    "low_performing_category", "reduction", "projected_lift",
                    "projected_revenue_increase", "projected_margin_improvement"
                ],
                description="Strategies to maximize profit margins and revenue"
            ),
            
            "supplier_negotiation": BusinessTemplate(
                name="Supplier Negotiation",
                template="""
**Supplier Analysis for {supplier_name}**:

**Current Relationship**:
- Annual spend: ${total_spend:,.2f}
- Average order size: ${avg_order_size:,.2f}
- Payment terms: {current_terms}
- Lead time: {lead_time} days

**Negotiation Strategy**:
1. **Volume Discount**: Request {discount_pct}% discount for orders > ${volume_threshold:,.2f}
   - Potential savings: ${annual_savings:,.2f}/year

2. **Payment Terms**: Negotiate Net {new_terms} terms (vs current {current_terms})
   - Cash flow improvement: ${cash_flow_benefit:,.2f}

3. **Exclusive Partnership**: Offer {exclusivity_percentage}% of {category} purchases
   - Request: {exclusive_benefits}

4. **Quality Improvements**: 
   - Reduce defect rate from {current_defect_rate}% to {target_defect_rate}%
   - Implement {quality_measures}

**Negotiation Points**:
- Leverage your {leverage_points}
- Emphasize {value_propositions}
- Address {supplier_concerns}

**Expected Outcome**: ${total_savings:,.2f} annual savings + improved terms
                """,
                variables=[
                    "supplier_name", "total_spend", "avg_order_size", "current_terms",
                    "lead_time", "discount_pct", "volume_threshold", "annual_savings",
                    "new_terms", "cash_flow_benefit", "exclusivity_percentage", "category",
                    "exclusive_benefits", "current_defect_rate", "target_defect_rate",
                    "quality_measures", "leverage_points", "value_propositions",
                    "supplier_concerns", "total_savings"
                ],
                description="Strategies for supplier negotiation and relationship management"
            ),
            
            "holiday_planning": BusinessTemplate(
                name="Holiday Planning",
                template="""
**Holiday Season Strategy for {holiday_name}**:

**Market Analysis**:
- Industry growth: {industry_growth}%
- Expected sales lift: {sales_multiplier}x normal volume
- Peak shopping period: {peak_period}
- Key trends: {key_trends}

**Inventory Strategy**:
1. **Top Categories**: Focus on {top_category} ({current_stock} units)
   - Increase stock by {stock_increase}% for holiday demand
   - Target margin: {target_margin}%

2. **Holiday Items**: 
   - {holiday_item_1}: Stock {holiday_stock_1} units (${holiday_price_1} each)
   - {holiday_item_2}: Stock {holiday_stock_2} units (${holiday_price_2} each)

3. **Gift Bundles**: Create {bundle_count} gift bundles
   - {bundle_1}: ${bundle_1_price} (${bundle_1_margin}% margin)
   - {bundle_2}: ${bundle_2_price} (${bundle_2_margin}% margin)

**Marketing Strategy**:
- Launch date: {launch_date}
- Promotion type: {promotion_type}
- Discount strategy: {discount_strategy}
- Social media: {social_media_plan}

**Operational Planning**:
- Staff increase: {staff_increase}% during peak
- Extended hours: {extended_hours}
- Delivery capacity: {delivery_capacity} orders/day

**Financial Projections**:
- Expected revenue: ${projected_revenue:,.2f}
- Profit margin: {projected_margin}%
- ROI: {projected_roi}%

**Risk Mitigation**:
- Backup suppliers: {backup_suppliers}
- Return policy: {return_policy}
- Inventory insurance: {inventory_insurance}
                """,
                variables=[
                    "holiday_name", "industry_growth", "sales_multiplier", "peak_period",
                    "key_trends", "top_category", "current_stock", "stock_increase",
                    "target_margin", "holiday_item_1", "holiday_stock_1", "holiday_price_1",
                    "holiday_item_2", "holiday_stock_2", "holiday_price_2", "bundle_count",
                    "bundle_1", "bundle_1_price", "bundle_1_margin", "bundle_2",
                    "bundle_2_price", "bundle_2_margin", "launch_date", "promotion_type",
                    "discount_strategy", "social_media_plan", "staff_increase", "extended_hours",
                    "delivery_capacity", "projected_revenue", "projected_margin", "projected_roi",
                    "backup_suppliers", "return_policy", "inventory_insurance"
                ],
                description="Comprehensive holiday season planning and strategy"
            )
        }
    
    def _initialize_base_context(self) -> str:
        """Initialize base business context."""
        return """
You are a retail strategy consultant specializing in inventory management and business optimization.

**Your Expertise**:
- Inventory optimization and demand forecasting
- Profit margin analysis and pricing strategies
- Supplier relationship management and negotiation
- Seasonal planning and holiday strategies
- Customer segmentation and market analysis
- Operational efficiency and cost reduction

**Your Approach**:
- Data-driven recommendations based on actual inventory data
- Practical, actionable strategies that can be implemented immediately
- Focus on measurable outcomes and ROI
- Consider both short-term gains and long-term sustainability
- Provide specific numbers, percentages, and concrete examples

**Communication Style**:
- Professional yet accessible
- Clear, concise explanations
- Use bullet points and structured formatting
- Include specific recommendations with expected outcomes
- Address potential challenges and mitigation strategies
        """
    
    def get_store_context(self, store_data: Dict[str, Any]) -> StoreContext:
        """
        Generate store-specific context from inventory data.
        
        Args:
            store_data: Dictionary containing store inventory data
            
        Returns:
            StoreContext object with store information
        """
        try:
            # Extract basic store information
            store_id = store_data.get('store_id', 'default')
            store_name = store_data.get('store_name', 'Main Store')
            store_type = store_data.get('store_type', 'retail')
            
            # Analyze inventory data
            df = store_data.get('inventory_df')
            if df is None or df.empty:
                return self._get_default_context(store_id, store_name, store_type)
            
            # Calculate metrics
            categories = df['Category'].unique().tolist() if 'Category' in df.columns else []
            total_items = len(df)
            
            # Find top category by count
            top_category = df['Category'].value_counts().index[0] if categories else 'Unknown'
            
            # Calculate profit margins if cost data available
            avg_profit_margin = 0.0
            top_margin_category = top_category
            
            if 'Price' in df.columns and 'Cost_Price' in df.columns:
                df['Profit_Margin'] = ((df['Price'] - df['Cost_Price']) / df['Price'] * 100)
                avg_profit_margin = df['Profit_Margin'].mean()
                
                # Find category with highest average margin
                if categories:
                    category_margins = df.groupby('Category')['Profit_Margin'].mean()
                    top_margin_category = category_margins.idxmax()
            
            return StoreContext(
                store_id=store_id,
                store_name=store_name,
                store_type=store_type,
                categories=categories,
                current_month=datetime.now().strftime('%B %Y'),
                profit_margin_target=0.35,  # 35% target
                low_stock_threshold=5,
                total_items=total_items,
                top_category=top_category,
                top_margin_category=top_margin_category,
                avg_profit_margin=avg_profit_margin
            )
            
        except Exception as e:
            logger.error(f"Error generating store context: {e}")
            return self._get_default_context(store_id, store_name, store_type)
    
    def _get_default_context(self, store_id: str, store_name: str, store_type: str) -> StoreContext:
        """Get default context when data analysis fails."""
        return StoreContext(
            store_id=store_id,
            store_name=store_name,
            store_type=store_type,
            categories=['Electronics', 'Clothing', 'Appliances'],
            current_month=datetime.now().strftime('%B %Y'),
            profit_margin_target=0.35,
            low_stock_threshold=5,
            total_items=0,
            top_category='Electronics',
            top_margin_category='Electronics',
            avg_profit_margin=0.28
        )
    
    def get_business_context(self, store_context: StoreContext) -> str:
        """
        Generate comprehensive business context for strategy queries.
        
        Args:
            store_context: StoreContext object with store information
            
        Returns:
            Formatted business context string
        """
        context = f"""
**Store Information**:
- Store: {store_context.store_name} ({store_context.store_id})
- Type: {store_context.store_type}
- Current Period: {store_context.current_month}
- Total Items: {store_context.total_items:,}

**Performance Metrics**:
- Top Category: {store_context.top_category}
- Highest Margin Category: {store_context.top_margin_category}
- Average Profit Margin: {store_context.avg_profit_margin:.1f}%
- Target Margin: {store_context.profit_margin_target:.1f}%

**Business Goals**:
- Increase profit margins from {store_context.avg_profit_margin:.1f}% to {store_context.profit_margin_target:.1f}% by Q4
- Optimize inventory turnover and reduce carrying costs
- Enhance customer experience and increase average order value
- Strengthen supplier relationships and negotiate better terms

**Available Categories**: {', '.join(store_context.categories)}

{self.base_context}
        """
        
        return context.strip()
    
    def get_template(self, template_name: str) -> Optional[BusinessTemplate]:
        """
        Get a specific business template.
        
        Args:
            template_name: Name of the template to retrieve
            
        Returns:
            BusinessTemplate object or None if not found
        """
        return self.templates.get(template_name)
    
    def process_template(self, template_name: str, variables: Dict[str, Any]) -> str:
        """
        Process a business template with provided variables.
        
        Args:
            template_name: Name of the template to process
            variables: Dictionary of variables to substitute
            
        Returns:
            Processed template string
        """
        template = self.get_template(template_name)
        if not template:
            logger.warning(f"Template not found: {template_name}")
            return f"Template '{template_name}' not available."
        
        try:
            # Format the template with variables
            processed = template.template.format(**variables)
            return processed.strip()
        except KeyError as e:
            logger.error(f"Missing variable in template {template_name}: {e}")
            return f"Error processing template: Missing variable {e}"
        except Exception as e:
            logger.error(f"Error processing template {template_name}: {e}")
            return f"Error processing template: {str(e)}"
    
    def get_available_templates(self) -> List[str]:
        """Get list of available template names."""
        return list(self.templates.keys())
    
    def get_template_variables(self, template_name: str) -> List[str]:
        """
        Get required variables for a specific template.
        
        Args:
            template_name: Name of the template
            
        Returns:
            List of required variable names
        """
        template = self.get_template(template_name)
        return template.variables if template else []
    
    def generate_strategy_context(self, question: str, store_context: StoreContext) -> str:
        """
        Generate comprehensive context for strategy questions.
        
        Args:
            question: User's strategy question
            store_context: Store-specific context
            
        Returns:
            Complete context for strategy processing
        """
        business_context = self.get_business_context(store_context)
        
        strategy_context = f"""
**User Question**: {question}

**Store Context**:
{business_context}

**Instructions**:
Based on the store context above, provide a comprehensive strategy recommendation that addresses the user's question. Use specific data points, metrics, and actionable recommendations. Include expected outcomes and implementation steps.
        """
        
        return strategy_context.strip()
    
    def add_custom_template(self, name: str, template: str, variables: List[str], description: str) -> None:
        """
        Add a custom business template.
        
        Args:
            name: Template name
            template: Template string with {variable} placeholders
            variables: List of required variables
            description: Template description
        """
        self.templates[name] = BusinessTemplate(
            name=name,
            template=template,
            variables=variables,
            description=description
        )
        logger.info(f"Added custom template: {name}")
    
    def get_template_info(self) -> Dict[str, Dict[str, Any]]:
        """Get information about all available templates."""
        return {
            name: {
                "description": template.description,
                "variables": template.variables,
                "variable_count": len(template.variables)
            }
            for name, template in self.templates.items()
        }
