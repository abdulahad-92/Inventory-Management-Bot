"""
Input Validation Module

This module provides comprehensive input validation, file validation,
data format validation, and security checks for the application.
"""

from typing import Dict, List, Optional, Any, Tuple, Union
import logging
import re
import os
import pandas as pd
import magic
from datetime import datetime, timedelta
from dataclasses import dataclass
import hashlib
import mimetypes

logger = logging.getLogger(__name__)

@dataclass
class ValidationResult:
    """Validation result data structure."""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    validated_data: Any = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class InputValidator:
    """
    Comprehensive input validation utility.
    
    Provides validation for files, data formats, user inputs,
    and security checks for the application.
    """
    
    def __init__(self):
        """Initialize the input validator."""
        # File validation settings
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        self.allowed_file_types = ['.xlsx', '.xls', '.csv']
        self.allowed_mime_types = [
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'application/vnd.ms-excel',
            'text/csv',
            'application/csv'
        ]
        
        # Security settings
        self.max_string_length = 10000
        self.dangerous_patterns = [
            r'<script.*?</script>',
            r'javascript:',
            r'vbscript:',
            r'data:text/html',
            r'<iframe.*?</iframe>',
            r'<object.*?</object>',
            r'<embed.*?</embed>'
        ]
        
        # Data validation patterns
        self.patterns = {
            'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            'phone': r'^\+?[\d\s\-\(\)]{10,}$',
            'url': r'^https?://[^\s/$.?#].[^\s]*$',
            'item_id': r'^[A-Za-z0-9_-]{1,50}$',
            'store_id': r'^[A-Za-z0-9_-]{1,30}$',
            'category': r'^[A-Za-z0-9\s_-]{1,50}$'
        }
    
    def validate_file(self, file_path: str, 
                     file_size: int = None,
                     file_type: str = None) -> ValidationResult:
        """
        Validate uploaded file.
        
        Args:
            file_path: Path to the file
            file_size: File size in bytes
            file_type: MIME type of the file
            
        Returns:
            ValidationResult with validation details
        """
        errors = []
        warnings = []
        metadata = {}
        
        try:
            # Check if file exists
            if not os.path.exists(file_path):
                errors.append("File does not exist")
                return ValidationResult(False, errors, warnings, None, metadata)
            
            # Get file size if not provided
            if file_size is None:
                file_size = os.path.getsize(file_path)
            
            # Validate file size
            if file_size > self.max_file_size:
                errors.append(f"File too large. Maximum size: {self.max_file_size // (1024*1024)}MB")
            
            if file_size == 0:
                errors.append("File is empty")
            
            # Get file extension
            file_ext = os.path.splitext(file_path)[1].lower()
            if file_ext not in self.allowed_file_types:
                errors.append(f"Unsupported file type. Allowed types: {', '.join(self.allowed_file_types)}")
            
            # Validate MIME type if provided
            if file_type:
                if file_type not in self.allowed_mime_types:
                    errors.append(f"Invalid MIME type: {file_type}")
            else:
                # Detect MIME type
                try:
                    detected_type = magic.from_file(file_path, mime=True)
                    if detected_type not in self.allowed_mime_types:
                        warnings.append(f"Detected MIME type may not be supported: {detected_type}")
                except Exception as e:
                    warnings.append(f"Could not detect MIME type: {e}")
            
            # Check file permissions
            if not os.access(file_path, os.R_OK):
                errors.append("File is not readable")
            
            # Security checks
            security_result = self._check_file_security(file_path)
            if not security_result.is_valid:
                errors.extend(security_result.errors)
                warnings.extend(security_result.warnings)
            
            # Add metadata
            metadata.update({
                'file_size': file_size,
                'file_extension': file_ext,
                'file_type': file_type,
                'is_readable': os.access(file_path, os.R_OK),
                'created_at': datetime.fromtimestamp(os.path.getctime(file_path)).isoformat(),
                'modified_at': datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat()
            })
            
            is_valid = len(errors) == 0
            
            return ValidationResult(is_valid, errors, warnings, file_path, metadata)
            
        except Exception as e:
            logger.error(f"Error validating file: {e}")
            return ValidationResult(False, [f"File validation error: {str(e)}"], warnings, None, metadata)
    
    def validate_dataframe(self, df: pd.DataFrame, 
                          required_columns: List[str] = None,
                          data_types: Dict[str, str] = None) -> ValidationResult:
        """
        Validate pandas DataFrame.
        
        Args:
            df: DataFrame to validate
            required_columns: List of required column names
            data_types: Expected data types for columns
            
        Returns:
            ValidationResult with validation details
        """
        errors = []
        warnings = []
        metadata = {}
        
        try:
            # Check if DataFrame is empty
            if df.empty:
                errors.append("DataFrame is empty")
                return ValidationResult(False, errors, warnings, None, metadata)
            
            # Validate required columns
            if required_columns:
                missing_columns = [col for col in required_columns if col not in df.columns]
                if missing_columns:
                    errors.append(f"Missing required columns: {', '.join(missing_columns)}")
            
            # Validate data types
            if data_types:
                for column, expected_type in data_types.items():
                    if column in df.columns:
                        actual_type = str(df[column].dtype)
                        if not self._is_compatible_type(actual_type, expected_type):
                            warnings.append(f"Column '{column}' has type {actual_type}, expected {expected_type}")
            
            # Check for completely empty rows
            empty_rows = df.isnull().all(axis=1).sum()
            if empty_rows > 0:
                warnings.append(f"Found {empty_rows} completely empty rows")
            
            # Check for duplicate rows
            duplicate_rows = df.duplicated().sum()
            if duplicate_rows > 0:
                warnings.append(f"Found {duplicate_rows} duplicate rows")
            
            # Validate specific column data
            column_validation = self._validate_dataframe_columns(df)
            errors.extend(column_validation['errors'])
            warnings.extend(column_validation['warnings'])
            
            # Add metadata
            metadata.update({
                'row_count': len(df),
                'column_count': len(df.columns),
                'columns': list(df.columns),
                'data_types': df.dtypes.to_dict(),
                'memory_usage': df.memory_usage(deep=True).sum(),
                'null_counts': df.isnull().sum().to_dict(),
                'duplicate_rows': duplicate_rows,
                'empty_rows': empty_rows
            })
            
            is_valid = len(errors) == 0
            
            return ValidationResult(is_valid, errors, warnings, df, metadata)
            
        except Exception as e:
            logger.error(f"Error validating DataFrame: {e}")
            return ValidationResult(False, [f"DataFrame validation error: {str(e)}"], warnings, None, metadata)
    
    def validate_user_input(self, input_data: str, 
                           input_type: str = "text",
                           max_length: int = None,
                           required: bool = True) -> ValidationResult:
        """
        Validate user input string.
        
        Args:
            input_data: Input string to validate
            input_type: Type of input (text, email, phone, etc.)
            max_length: Maximum allowed length
            required: Whether input is required
            
        Returns:
            ValidationResult with validation details
        """
        errors = []
        warnings = []
        metadata = {}
        
        try:
            # Check if input is provided
            if not input_data and required:
                errors.append("Input is required")
                return ValidationResult(False, errors, warnings, None, metadata)
            
            if not input_data:
                return ValidationResult(True, errors, warnings, "", metadata)
            
            # Check input length
            input_length = len(input_data)
            max_len = max_length or self.max_string_length
            
            if input_length > max_len:
                errors.append(f"Input too long. Maximum length: {max_len}")
            
            # Security validation
            security_result = self._validate_input_security(input_data)
            if not security_result.is_valid:
                errors.extend(security_result.errors)
                warnings.extend(security_result.warnings)
            
            # Type-specific validation
            if input_type in self.patterns:
                pattern = self.patterns[input_type]
                if not re.match(pattern, input_data):
                    errors.append(f"Invalid {input_type} format")
            
            # Add metadata
            metadata.update({
                'input_type': input_type,
                'input_length': input_length,
                'max_length': max_len,
                'is_required': required
            })
            
            is_valid = len(errors) == 0
            
            return ValidationResult(is_valid, errors, warnings, input_data, metadata)
            
        except Exception as e:
            logger.error(f"Error validating user input: {e}")
            return ValidationResult(False, [f"Input validation error: {str(e)}"], warnings, None, metadata)
    
    def validate_store_data(self, store_data: Dict[str, Any]) -> ValidationResult:
        """
        Validate store data structure.
        
        Args:
            store_data: Store data dictionary
            
        Returns:
            ValidationResult with validation details
        """
        errors = []
        warnings = []
        metadata = {}
        
        try:
            # Required fields
            required_fields = ['store_id', 'store_name']
            for field in required_fields:
                if field not in store_data:
                    errors.append(f"Missing required field: {field}")
            
            # Validate store_id
            if 'store_id' in store_data:
                store_id_result = self.validate_user_input(
                    store_data['store_id'], 'store_id', max_length=30
                )
                if not store_id_result.is_valid:
                    errors.extend(store_id_result.errors)
            
            # Validate store_name
            if 'store_name' in store_data:
                store_name_result = self.validate_user_input(
                    store_data['store_name'], 'text', max_length=100
                )
                if not store_name_result.is_valid:
                    errors.extend(store_name_result.errors)
            
            # Validate store_type
            if 'store_type' in store_data:
                valid_types = ['retail', 'outlet', 'online', 'warehouse']
                if store_data['store_type'] not in valid_types:
                    warnings.append(f"Unknown store type: {store_data['store_type']}")
            
            # Validate categories
            if 'categories' in store_data:
                if not isinstance(store_data['categories'], list):
                    errors.append("Categories must be a list")
                else:
                    for category in store_data['categories']:
                        category_result = self.validate_user_input(
                            category, 'category', max_length=50
                        )
                        if not category_result.is_valid:
                            warnings.append(f"Invalid category format: {category}")
            
            # Add metadata
            metadata.update({
                'store_id': store_data.get('store_id', ''),
                'store_name': store_data.get('store_name', ''),
                'store_type': store_data.get('store_type', ''),
                'categories_count': len(store_data.get('categories', [])),
                'fields_present': list(store_data.keys())
            })
            
            is_valid = len(errors) == 0
            
            return ValidationResult(is_valid, errors, warnings, store_data, metadata)
            
        except Exception as e:
            logger.error(f"Error validating store data: {e}")
            return ValidationResult(False, [f"Store data validation error: {str(e)}"], warnings, None, metadata)
    
    def validate_inventory_data(self, inventory_data: Dict[str, Any]) -> ValidationResult:
        """
        Validate inventory data structure.
        
        Args:
            inventory_data: Inventory data dictionary
            
        Returns:
            ValidationResult with validation details
        """
        errors = []
        warnings = []
        metadata = {}
        
        try:
            # Check if inventory_df exists
            if 'inventory_df' not in inventory_data:
                errors.append("Missing inventory_df in data")
                return ValidationResult(False, errors, warnings, None, metadata)
            
            df = inventory_data['inventory_df']
            
            # Validate DataFrame
            df_result = self.validate_dataframe(df)
            if not df_result.is_valid:
                errors.extend(df_result.errors)
                warnings.extend(df_result.warnings)
            
            # Validate required inventory columns
            required_columns = ['Item_ID', 'Item_Name', 'Category', 'Quantity', 'Price']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                errors.append(f"Missing required inventory columns: {', '.join(missing_columns)}")
            
            # Validate data integrity
            if 'Item_ID' in df.columns:
                # Check for duplicate Item_IDs
                duplicate_ids = df['Item_ID'].duplicated().sum()
                if duplicate_ids > 0:
                    errors.append(f"Found {duplicate_ids} duplicate Item_IDs")
            
            if 'Quantity' in df.columns:
                # Check for negative quantities
                negative_quantities = (df['Quantity'] < 0).sum()
                if negative_quantities > 0:
                    errors.append(f"Found {negative_quantities} items with negative quantities")
            
            if 'Price' in df.columns:
                # Check for invalid prices
                invalid_prices = (df['Price'] <= 0).sum()
                if invalid_prices > 0:
                    errors.append(f"Found {invalid_prices} items with invalid prices")
            
            # Add metadata
            metadata.update({
                'total_items': len(df),
                'required_columns_present': all(col in df.columns for col in required_columns),
                'data_quality_score': self._calculate_data_quality_score(df),
                'validation_timestamp': datetime.now().isoformat()
            })
            
            is_valid = len(errors) == 0
            
            return ValidationResult(is_valid, errors, warnings, inventory_data, metadata)
            
        except Exception as e:
            logger.error(f"Error validating inventory data: {e}")
            return ValidationResult(False, [f"Inventory data validation error: {str(e)}"], warnings, None, metadata)
    
    def _check_file_security(self, file_path: str) -> ValidationResult:
        """Check file for security issues."""
        errors = []
        warnings = []
        
        try:
            # Check file size for potential DoS
            file_size = os.path.getsize(file_path)
            if file_size > self.max_file_size * 2:  # Allow some buffer
                warnings.append("File size is very large, may cause performance issues")
            
            # Check file extension vs content
            file_ext = os.path.splitext(file_path)[1].lower()
            try:
                detected_type = magic.from_file(file_path, mime=True)
                expected_mime = mimetypes.guess_type(file_path)[0]
                
                if expected_mime and detected_type != expected_mime:
                    warnings.append(f"File extension doesn't match content type")
            except Exception:
                warnings.append("Could not verify file content type")
            
            # Check for suspicious patterns in text files
            if file_ext == '.csv':
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read(1000)  # Read first 1000 chars
                        for pattern in self.dangerous_patterns:
                            if re.search(pattern, content, re.IGNORECASE):
                                errors.append(f"Potentially dangerous content detected: {pattern}")
                except Exception:
                    warnings.append("Could not scan file content for security issues")
            
            return ValidationResult(len(errors) == 0, errors, warnings, None, {})
            
        except Exception as e:
            return ValidationResult(False, [f"Security check error: {str(e)}"], warnings, None, {})
    
    def _validate_input_security(self, input_data: str) -> ValidationResult:
        """Validate input for security issues."""
        errors = []
        warnings = []
        
        try:
            # Check for dangerous patterns
            for pattern in self.dangerous_patterns:
                if re.search(pattern, input_data, re.IGNORECASE):
                    errors.append(f"Potentially dangerous content detected: {pattern}")
            
            # Check for SQL injection patterns
            sql_patterns = [
                r'union\s+select',
                r'drop\s+table',
                r'delete\s+from',
                r'insert\s+into',
                r'update\s+set'
            ]
            
            for pattern in sql_patterns:
                if re.search(pattern, input_data, re.IGNORECASE):
                    warnings.append(f"Potential SQL injection pattern detected: {pattern}")
            
            # Check for excessive special characters
            special_char_count = len(re.findall(r'[^\w\s]', input_data))
            if special_char_count > len(input_data) * 0.3:
                warnings.append("High ratio of special characters detected")
            
            return ValidationResult(len(errors) == 0, errors, warnings, None, {})
            
        except Exception as e:
            return ValidationResult(False, [f"Security validation error: {str(e)}"], warnings, None, {})
    
    def _validate_dataframe_columns(self, df: pd.DataFrame) -> Dict[str, List[str]]:
        """Validate DataFrame columns for data quality."""
        errors = []
        warnings = []
        
        try:
            # Check for columns with all null values
            for column in df.columns:
                null_count = df[column].isnull().sum()
                if null_count == len(df):
                    warnings.append(f"Column '{column}' contains only null values")
                
                # Check for columns with mostly null values
                null_ratio = null_count / len(df)
                if null_ratio > 0.8:
                    warnings.append(f"Column '{column}' has {null_ratio:.1%} null values")
            
            # Check for columns with constant values
            for column in df.columns:
                if df[column].nunique() == 1 and not df[column].isnull().all():
                    warnings.append(f"Column '{column}' has only one unique value")
            
            return {'errors': errors, 'warnings': warnings}
            
        except Exception as e:
            return {'errors': [f"Column validation error: {str(e)}"], 'warnings': warnings}
    
    def _is_compatible_type(self, actual_type: str, expected_type: str) -> bool:
        """Check if actual data type is compatible with expected type."""
        type_mapping = {
            'int64': ['int', 'integer', 'int64'],
            'float64': ['float', 'float64', 'double'],
            'object': ['string', 'str', 'object', 'text'],
            'bool': ['boolean', 'bool'],
            'datetime64[ns]': ['datetime', 'date', 'timestamp']
        }
        
        for compatible_types in type_mapping.values():
            if actual_type in compatible_types and expected_type in compatible_types:
                return True
        
        return False
    
    def _calculate_data_quality_score(self, df: pd.DataFrame) -> float:
        """Calculate data quality score (0-1)."""
        try:
            if df.empty:
                return 0.0
            
            score = 1.0
            
            # Penalize for null values
            null_ratio = df.isnull().sum().sum() / (len(df) * len(df.columns))
            score -= null_ratio * 0.3
            
            # Penalize for duplicate rows
            duplicate_ratio = df.duplicated().sum() / len(df)
            score -= duplicate_ratio * 0.2
            
            # Penalize for completely empty rows
            empty_row_ratio = df.isnull().all(axis=1).sum() / len(df)
            score -= empty_row_ratio * 0.3
            
            # Penalize for columns with all null values
            empty_column_ratio = df.isnull().all().sum() / len(df.columns)
            score -= empty_column_ratio * 0.2
            
            return max(0.0, min(1.0, score))
            
        except Exception as e:
            logger.error(f"Error calculating data quality score: {e}")
            return 0.0
    
    def get_validation_stats(self) -> Dict[str, Any]:
        """Get validation statistics."""
        return {
            'max_file_size_mb': self.max_file_size // (1024 * 1024),
            'allowed_file_types': self.allowed_file_types,
            'allowed_mime_types': self.allowed_mime_types,
            'max_string_length': self.max_string_length,
            'supported_patterns': list(self.patterns.keys()),
            'dangerous_patterns_count': len(self.dangerous_patterns)
        }
