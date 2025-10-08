"""
Response Generator Module

This module handles response formatting, styling, and generation
for different types of queries and responses.
"""

from typing import Dict, List, Optional, Any, Union
import logging
import json
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import re

logger = logging.getLogger(__name__)

class ResponseType(Enum):
    """Types of responses."""
    DATA_QUERY = "data_query"
    STRATEGY_QUERY = "strategy_query"
    GENERAL = "general"
    ERROR = "error"
    SUCCESS = "success"
    WARNING = "warning"

@dataclass
class ResponseMetadata:
    """Metadata for generated responses."""
    response_type: ResponseType
    confidence: float
    processing_time_ms: int
    source: str
    timestamp: str
    variables_used: List[str] = None

class ResponseGenerator:
    """
    Generates and formats responses for different query types.
    
    Handles response styling, formatting, validation, and
    provides consistent response structure across the application.
    """
    
    def __init__(self):
        """Initialize the response generator."""
        # Response templates and styling
        self.response_templates = {
            ResponseType.DATA_QUERY: {
                "prefix": "📊 **Data Analysis**",
                "style": "data",
                "icon": "📊"
            },
            ResponseType.STRATEGY_QUERY: {
                "prefix": "🎯 **Business Strategy**",
                "style": "strategy",
                "icon": "🎯"
            },
            ResponseType.GENERAL: {
                "prefix": "💬 **Assistant**",
                "style": "general",
                "icon": "💬"
            },
            ResponseType.ERROR: {
                "prefix": "❌ **Error**",
                "style": "error",
                "icon": "❌"
            },
            ResponseType.SUCCESS: {
                "prefix": "✅ **Success**",
                "style": "success",
                "icon": "✅"
            },
            ResponseType.WARNING: {
                "prefix": "⚠️ **Warning**",
                "style": "warning",
                "icon": "⚠️"
            }
        }
        
        # Response formatting rules
        self.formatting_rules = {
            "max_length": 2000,
            "min_confidence": 0.1,
            "include_timestamp": True,
            "include_metadata": True
        }
    
    def generate_response(self, content: str, response_type: ResponseType,
                        confidence: float = 1.0, source: str = "system",
                        processing_time_ms: int = 0,
                        variables_used: List[str] = None) -> Dict[str, Any]:
        """
        Generate a formatted response.
        
        Args:
            content: Response content
            response_type: Type of response
            confidence: Confidence score (0-1)
            source: Source of the response
            processing_time_ms: Processing time in milliseconds
            variables_used: List of variables used in generation
            
        Returns:
            Formatted response dictionary
        """
        try:
            # Validate and clean content
            cleaned_content = self._clean_content(content)
            
            # Create metadata
            metadata = ResponseMetadata(
                response_type=response_type,
                confidence=confidence,
                processing_time_ms=processing_time_ms,
                source=source,
                timestamp=datetime.now().isoformat(),
                variables_used=variables_used or []
            )
            
            # Get template for response type
            template = self.response_templates.get(response_type, self.response_templates[ResponseType.GENERAL])
            
            # Format the response
            formatted_response = self._format_response(cleaned_content, template, metadata)
            
            # Create response dictionary
            response = {
                "content": formatted_response,
                "raw_content": cleaned_content,
                "type": response_type.value,
                "confidence": confidence,
                "source": source,
                "timestamp": metadata.timestamp,
                "processing_time_ms": processing_time_ms,
                "metadata": {
                    "variables_used": variables_used or [],
                    "template_used": template["style"],
                    "formatted": True
                }
            }
            
            # Add validation results
            response["validation"] = self._validate_response(response)
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return self._generate_error_response(f"Error generating response: {str(e)}")
    
    def _clean_content(self, content: str) -> str:
        """
        Clean and validate response content.
        
        Args:
            content: Raw content to clean
            
        Returns:
            Cleaned content
        """
        if not content or not isinstance(content, str):
            return "No content provided."
        
        # Remove excessive whitespace
        cleaned = re.sub(r'\s+', ' ', content.strip())
        
        # Truncate if too long
        max_length = self.formatting_rules["max_length"]
        if len(cleaned) > max_length:
            cleaned = cleaned[:max_length-3] + "..."
        
        # Remove potentially harmful content
        cleaned = self._sanitize_content(cleaned)
        
        return cleaned
    
    def _sanitize_content(self, content: str) -> str:
        """
        Sanitize content for security.
        
        Args:
            content: Content to sanitize
            
        Returns:
            Sanitized content
        """
        # Remove script tags
        content = re.sub(r'<script.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
        
        # Remove potentially dangerous HTML
        content = re.sub(r'<[^>]*>', '', content)
        
        # Remove excessive special characters
        content = re.sub(r'[^\w\s.,!?;:()\-\[\]{}"\'@#$%&*+=/\\|`~]', '', content)
        
        return content
    
    def _format_response(self, content: str, template: Dict[str, str], 
                        metadata: ResponseMetadata) -> str:
        """
        Format response using template and metadata.
        
        Args:
            content: Response content
            template: Template configuration
            metadata: Response metadata
            
        Returns:
            Formatted response string
        """
        try:
            # Start with template prefix
            formatted = f"{template['prefix']}\n\n"
            
            # Add content
            formatted += content
            
            # Add metadata if enabled
            if self.formatting_rules["include_metadata"]:
                formatted += self._add_metadata_footer(metadata)
            
            # Add timestamp if enabled
            if self.formatting_rules["include_timestamp"]:
                formatted += f"\n\n*Generated at {metadata.timestamp}*"
            
            return formatted
            
        except Exception as e:
            logger.error(f"Error formatting response: {e}")
            return content  # Return original content if formatting fails
    
    def _add_metadata_footer(self, metadata: ResponseMetadata) -> str:
        """Add metadata footer to response."""
        footer_parts = []
        
        # Add confidence if low
        if metadata.confidence < 0.7:
            footer_parts.append(f"*Confidence: {metadata.confidence:.1%}*")
        
        # Add processing time if significant
        if metadata.processing_time_ms > 1000:
            footer_parts.append(f"*Processing time: {metadata.processing_time_ms}ms*")
        
        # Add source if not system
        if metadata.source != "system":
            footer_parts.append(f"*Source: {metadata.source}*")
        
        if footer_parts:
            return f"\n\n{' | '.join(footer_parts)}"
        
        return ""
    
    def _validate_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate response quality and completeness.
        
        Args:
            response: Response dictionary to validate
            
        Returns:
            Validation results
        """
        validation = {
            "is_valid": True,
            "warnings": [],
            "errors": [],
            "quality_score": 0.0
        }
        
        try:
            content = response.get("content", "")
            confidence = response.get("confidence", 0.0)
            
            # Check content length
            if len(content) < 10:
                validation["warnings"].append("Response content is very short")
            elif len(content) > 1500:
                validation["warnings"].append("Response content is very long")
            
            # Check confidence
            if confidence < 0.3:
                validation["warnings"].append("Low confidence response")
            elif confidence < 0.1:
                validation["errors"].append("Very low confidence response")
                validation["is_valid"] = False
            
            # Check for error indicators
            error_indicators = ["error:", "failed", "unable to", "cannot", "not found"]
            if any(indicator in content.lower() for indicator in error_indicators):
                validation["warnings"].append("Response may contain error indicators")
            
            # Calculate quality score
            quality_score = 0.0
            
            # Length score (0-0.3)
            length_score = min(len(content) / 500, 1.0) * 0.3
            quality_score += length_score
            
            # Confidence score (0-0.4)
            confidence_score = confidence * 0.4
            quality_score += confidence_score
            
            # Content quality score (0-0.3)
            content_score = 0.0
            if len(content) > 50:
                content_score += 0.1
            if any(char in content for char in ['.', '!', '?']):  # Has sentences
                content_score += 0.1
            if len(content.split()) > 10:  # Has multiple words
                content_score += 0.1
            quality_score += content_score
            
            validation["quality_score"] = min(quality_score, 1.0)
            
            # Overall validation
            if validation["errors"]:
                validation["is_valid"] = False
            elif validation["quality_score"] < 0.3:
                validation["warnings"].append("Low quality response")
            
        except Exception as e:
            logger.error(f"Error validating response: {e}")
            validation["errors"].append(f"Validation error: {str(e)}")
            validation["is_valid"] = False
        
        return validation
    
    def generate_data_response(self, data: Any, analysis: str = "",
                             confidence: float = 1.0) -> Dict[str, Any]:
        """
        Generate a data-focused response.
        
        Args:
            data: Data to present
            analysis: Analysis of the data
            confidence: Confidence in the analysis
            
        Returns:
            Formatted data response
        """
        try:
            # Format data based on type
            if isinstance(data, (list, tuple)):
                formatted_data = self._format_list_data(data)
            elif isinstance(data, dict):
                formatted_data = self._format_dict_data(data)
            elif hasattr(data, 'to_dict'):  # Pandas DataFrame
                formatted_data = self._format_dataframe_data(data)
            else:
                formatted_data = str(data)
            
            # Combine data and analysis
            content = f"{formatted_data}\n\n{analysis}" if analysis else formatted_data
            
            return self.generate_response(
                content=content,
                response_type=ResponseType.DATA_QUERY,
                confidence=confidence,
                source="data_analysis"
            )
            
        except Exception as e:
            logger.error(f"Error generating data response: {e}")
            return self._generate_error_response(f"Error generating data response: {str(e)}")
    
    def generate_strategy_response(self, strategy: str, template_used: str = "",
                                 confidence: float = 1.0) -> Dict[str, Any]:
        """
        Generate a strategy-focused response.
        
        Args:
            strategy: Strategy content
            template_used: Template that was used
            confidence: Confidence in the strategy
            
        Returns:
            Formatted strategy response
        """
        try:
            # Add template information if provided
            if template_used:
                content = f"**Strategy Template**: {template_used}\n\n{strategy}"
            else:
                content = strategy
            
            return self.generate_response(
                content=content,
                response_type=ResponseType.STRATEGY_QUERY,
                confidence=confidence,
                source="strategy_engine"
            )
            
        except Exception as e:
            logger.error(f"Error generating strategy response: {e}")
            return self._generate_error_response(f"Error generating strategy response: {str(e)}")
    
    def generate_error_response(self, error_message: str, 
                              error_type: str = "general") -> Dict[str, Any]:
        """
        Generate an error response.
        
        Args:
            error_message: Error message to display
            error_type: Type of error
            
        Returns:
            Formatted error response
        """
        return self._generate_error_response(error_message, error_type)
    
    def _generate_error_response(self, error_message: str, 
                               error_type: str = "general") -> Dict[str, Any]:
        """Generate error response with proper formatting."""
        content = f"**Error Type**: {error_type}\n\n{error_message}"
        
        return self.generate_response(
            content=content,
            response_type=ResponseType.ERROR,
            confidence=0.0,
            source="error_handler"
        )
    
    def _format_list_data(self, data: List[Any]) -> str:
        """Format list data for display."""
        if not data:
            return "No data available."
        
        formatted_items = []
        for i, item in enumerate(data[:10], 1):  # Limit to 10 items
            if isinstance(item, dict):
                formatted_items.append(f"{i}. {self._format_dict_item(item)}")
            else:
                formatted_items.append(f"{i}. {str(item)}")
        
        if len(data) > 10:
            formatted_items.append(f"... and {len(data) - 10} more items")
        
        return "\n".join(formatted_items)
    
    def _format_dict_data(self, data: Dict[str, Any]) -> str:
        """Format dictionary data for display."""
        if not data:
            return "No data available."
        
        formatted_items = []
        for key, value in data.items():
            formatted_items.append(f"**{key}**: {value}")
        
        return "\n".join(formatted_items)
    
    def _format_dataframe_data(self, df) -> str:
        """Format DataFrame data for display."""
        try:
            if df.empty:
                return "No data available."
            
            # Get basic info
            info = f"**Data Summary**:\n"
            info += f"- Rows: {len(df)}\n"
            info += f"- Columns: {len(df.columns)}\n"
            
            # Show first few rows
            if len(df) > 0:
                info += f"\n**Sample Data**:\n"
                sample = df.head(5)
                info += sample.to_string(index=False)
            
            return info
            
        except Exception as e:
            logger.error(f"Error formatting DataFrame: {e}")
            return f"Error formatting data: {str(e)}"
    
    def _format_dict_item(self, item: Dict[str, Any]) -> str:
        """Format a single dictionary item."""
        if len(item) <= 3:
            return ", ".join(f"{k}: {v}" for k, v in item.items())
        else:
            return f"{len(item)} fields: {', '.join(item.keys())}"
    
    def get_response_stats(self) -> Dict[str, Any]:
        """Get response generation statistics."""
        return {
            "templates_available": len(self.response_templates),
            "formatting_rules": self.formatting_rules,
            "supported_types": [rt.value for rt in ResponseType]
        }
    
    def update_formatting_rules(self, rules: Dict[str, Any]):
        """
        Update formatting rules.
        
        Args:
            rules: Dictionary of formatting rules to update
        """
        self.formatting_rules.update(rules)
        logger.info(f"Formatting rules updated: {rules}")
    
    def add_custom_template(self, response_type: ResponseType, 
                          template: Dict[str, str]):
        """
        Add a custom response template.
        
        Args:
            response_type: Type of response
            template: Template configuration
        """
        self.response_templates[response_type] = template
        logger.info(f"Custom template added for {response_type.value}")
