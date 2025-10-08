"""
File Uploader Module

This module provides Streamlit UI components for file upload,
validation, and processing of inventory data files.
"""

from typing import Dict, List, Optional, Any, Tuple, Callable
import logging
import streamlit as st
import pandas as pd
import os
from datetime import datetime
from dataclasses import dataclass
import json

logger = logging.getLogger(__name__)

@dataclass
class UploadResult:
    """File upload result data structure."""
    success: bool
    file_path: str
    file_name: str
    file_size: int
    file_type: str
    data_frame: Optional[pd.DataFrame] = None
    error_message: str = ""
    validation_errors: List[str] = None

class FileUploader:
    """
    Handles file upload UI components and file processing.
    
    Provides drag-and-drop file upload, validation, progress tracking,
    and integration with data processing modules.
    """
    
    def __init__(self, 
                 allowed_types: List[str] = None,
                 max_file_size_mb: int = 10,
                 on_upload_callback: Callable = None):
        """
        Initialize the file uploader.
        
        Args:
            allowed_types: List of allowed file extensions
            max_file_size_mb: Maximum file size in MB
            on_upload_callback: Callback function for successful uploads
        """
        self.allowed_types = allowed_types or [".xlsx", ".xls", ".csv"]
        self.max_file_size_bytes = max_file_size_mb * 1024 * 1024
        self.on_upload_callback = on_upload_callback
        
        # Upload settings
        self.upload_key = "file_uploader"
        self.progress_key = "upload_progress"
        self.validation_key = "upload_validation"
        
        # Initialize session state
        self._initialize_upload_state()
    
    def _initialize_upload_state(self):
        """Initialize upload-related session state."""
        if self.progress_key not in st.session_state:
            st.session_state[self.progress_key] = {
                "is_uploading": False,
                "progress": 0,
                "status": "Ready"
            }
        
        if self.validation_key not in st.session_state:
            st.session_state[self.validation_key] = {
                "is_validating": False,
                "validation_results": None,
                "errors": []
            }
    
    def render_file_uploader(self, 
                           title: str = "Upload Inventory Data",
                           help_text: str = None) -> Optional[UploadResult]:
        """
        Render the file uploader component.
        
        Args:
            title: Title for the uploader
            help_text: Help text to display
            
        Returns:
            UploadResult if file uploaded successfully, None otherwise
        """
        try:
            with st.container():
                # Uploader title and help
                st.subheader(title)
                if help_text:
                    st.info(help_text)
                
                # File upload widget
                uploaded_file = st.file_uploader(
                    "Choose a file",
                    type=[ext.lstrip('.') for ext in self.allowed_types],
                    key=self.upload_key,
                    help=f"Supported formats: {', '.join(self.allowed_types)}. Max size: {self.max_file_size_bytes // (1024*1024)}MB"
                )
                
                if uploaded_file is not None:
                    # Process the uploaded file
                    result = self._process_uploaded_file(uploaded_file)
                    
                    if result.success:
                        st.success(f"✅ File uploaded successfully: {result.file_name}")
                        
                        # Show file info
                        self._display_file_info(result)
                        
                        # Show validation results if any
                        if result.validation_errors:
                            self._display_validation_errors(result.validation_errors)
                        
                        # Call callback if provided
                        if self.on_upload_callback:
                            self.on_upload_callback(result)
                        
                        return result
                    else:
                        st.error(f"❌ Upload failed: {result.error_message}")
                        return None
                
                # Show upload instructions
                self._render_upload_instructions()
                
                return None
                
        except Exception as e:
            logger.error(f"Error rendering file uploader: {e}")
            st.error(f"Error loading file uploader: {str(e)}")
            return None
    
    def _process_uploaded_file(self, uploaded_file) -> UploadResult:
        """
        Process an uploaded file.
        
        Args:
            uploaded_file: Streamlit uploaded file object
            
        Returns:
            UploadResult with processing results
        """
        try:
            # Update progress
            self._update_progress(10, "Processing file...")
            
            # Validate file
            validation_result = self._validate_file(uploaded_file)
            if not validation_result["valid"]:
                return UploadResult(
                    success=False,
                    file_path="",
                    file_name=uploaded_file.name,
                    file_size=uploaded_file.size,
                    file_type=uploaded_file.type,
                    error_message=validation_result["error"]
                )
            
            # Update progress
            self._update_progress(30, "Reading file...")
            
            # Read file content
            data_frame = self._read_file_content(uploaded_file)
            if data_frame is None:
                return UploadResult(
                    success=False,
                    file_path="",
                    file_name=uploaded_file.name,
                    file_size=uploaded_file.size,
                    file_type=uploaded_file.type,
                    error_message="Failed to read file content"
                )
            
            # Update progress
            self._update_progress(60, "Validating data...")
            
            # Validate data content
            validation_errors = self._validate_data_content(data_frame)
            
            # Update progress
            self._update_progress(90, "Saving file...")
            
            # Save file to temporary location
            file_path = self._save_uploaded_file(uploaded_file)
            
            # Update progress
            self._update_progress(100, "Complete!")
            
            # Create result
            result = UploadResult(
                success=True,
                file_path=file_path,
                file_name=uploaded_file.name,
                file_size=uploaded_file.size,
                file_type=uploaded_file.type,
                data_frame=data_frame,
                validation_errors=validation_errors
            )
            
            # Reset progress
            self._reset_progress()
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing uploaded file: {e}")
            self._reset_progress()
            return UploadResult(
                success=False,
                file_path="",
                file_name=uploaded_file.name,
                file_size=uploaded_file.size,
                file_type=uploaded_file.type,
                error_message=str(e)
            )
    
    def _validate_file(self, uploaded_file) -> Dict[str, Any]:
        """
        Validate uploaded file.
        
        Args:
            uploaded_file: Streamlit uploaded file object
            
        Returns:
            Validation result dictionary
        """
        try:
            # Check file size
            if uploaded_file.size > self.max_file_size_bytes:
                return {
                    "valid": False,
                    "error": f"File too large. Maximum size: {self.max_file_size_bytes // (1024*1024)}MB"
                }
            
            # Check file type
            file_ext = os.path.splitext(uploaded_file.name)[1].lower()
            if file_ext not in self.allowed_types:
                return {
                    "valid": False,
                    "error": f"Unsupported file type. Allowed types: {', '.join(self.allowed_types)}"
                }
            
            # Check if file is empty
            if uploaded_file.size == 0:
                return {
                    "valid": False,
                    "error": "File is empty"
                }
            
            return {"valid": True, "error": None}
            
        except Exception as e:
            logger.error(f"Error validating file: {e}")
            return {"valid": False, "error": f"Validation error: {str(e)}"}
    
    def _read_file_content(self, uploaded_file) -> Optional[pd.DataFrame]:
        """
        Read file content into DataFrame.
        
        Args:
            uploaded_file: Streamlit uploaded file object
            
        Returns:
            DataFrame with file content or None if error
        """
        try:
            file_ext = os.path.splitext(uploaded_file.name)[1].lower()
            
            if file_ext in [".xlsx", ".xls"]:
                return pd.read_excel(uploaded_file)
            elif file_ext == ".csv":
                return pd.read_csv(uploaded_file)
            else:
                logger.error(f"Unsupported file type: {file_ext}")
                return None
                
        except Exception as e:
            logger.error(f"Error reading file content: {e}")
            return None
    
    def _validate_data_content(self, df: pd.DataFrame) -> List[str]:
        """
        Validate data content.
        
        Args:
            df: DataFrame to validate
            
        Returns:
            List of validation errors
        """
        errors = []
        
        try:
            # Check if DataFrame is empty
            if df.empty:
                errors.append("File contains no data")
                return errors
            
            # Check for required columns (basic inventory columns)
            required_columns = ["Item_ID", "Item_Name", "Category", "Quantity", "Price"]
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                errors.append(f"Missing required columns: {', '.join(missing_columns)}")
            
            # Check for completely empty rows
            empty_rows = df.isnull().all(axis=1).sum()
            if empty_rows > 0:
                errors.append(f"Found {empty_rows} completely empty rows")
            
            # Check for duplicate Item_IDs
            if "Item_ID" in df.columns:
                duplicate_ids = df["Item_ID"].duplicated().sum()
                if duplicate_ids > 0:
                    errors.append(f"Found {duplicate_ids} duplicate Item_IDs")
            
            # Check for negative quantities
            if "Quantity" in df.columns:
                negative_quantities = (df["Quantity"] < 0).sum()
                if negative_quantities > 0:
                    errors.append(f"Found {negative_quantities} items with negative quantities")
            
            # Check for zero or negative prices
            if "Price" in df.columns:
                invalid_prices = (df["Price"] <= 0).sum()
                if invalid_prices > 0:
                    errors.append(f"Found {invalid_prices} items with invalid prices")
            
        except Exception as e:
            logger.error(f"Error validating data content: {e}")
            errors.append(f"Data validation error: {str(e)}")
        
        return errors
    
    def _save_uploaded_file(self, uploaded_file) -> str:
        """
        Save uploaded file to temporary location.
        
        Args:
            uploaded_file: Streamlit uploaded file object
            
        Returns:
            Path to saved file
        """
        try:
            # Create uploads directory if it doesn't exist
            uploads_dir = "./data/uploads"
            os.makedirs(uploads_dir, exist_ok=True)
            
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_name = f"{timestamp}_{uploaded_file.name}"
            file_path = os.path.join(uploads_dir, file_name)
            
            # Save file
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            logger.info(f"File saved to: {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"Error saving uploaded file: {e}")
            raise
    
    def _display_file_info(self, result: UploadResult):
        """Display file information after successful upload."""
        try:
            with st.expander("📄 File Information", expanded=False):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**File Name**: {result.file_name}")
                    st.write(f"**File Size**: {result.file_size:,} bytes")
                    st.write(f"**File Type**: {result.file_type}")
                
                with col2:
                    st.write(f"**Rows**: {len(result.data_frame):,}")
                    st.write(f"**Columns**: {len(result.data_frame.columns)}")
                    st.write(f"**Uploaded**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                
                # Show data preview
                if result.data_frame is not None:
                    st.write("**Data Preview**:")
                    st.dataframe(result.data_frame.head(10), use_container_width=True)
                    
        except Exception as e:
            logger.error(f"Error displaying file info: {e}")
    
    def _display_validation_errors(self, errors: List[str]):
        """Display validation errors."""
        try:
            if not errors:
                return
            
            with st.expander("⚠️ Validation Warnings", expanded=True):
                for error in errors:
                    st.warning(f"• {error}")
                    
        except Exception as e:
            logger.error(f"Error displaying validation errors: {e}")
    
    def _render_upload_instructions(self):
        """Render upload instructions and examples."""
        try:
            with st.expander("📋 Upload Instructions", expanded=False):
                st.markdown("""
                **Supported File Formats:**
                - Excel files (.xlsx, .xls)
                - CSV files (.csv)
                
                **Required Columns:**
                - `Item_ID`: Unique identifier for each item
                - `Item_Name`: Name of the product
                - `Category`: Product category
                - `Quantity`: Current stock quantity
                - `Price`: Selling price per unit
                
                **Optional Enhanced Columns:**
                - `Last_Restock`: Date of last restock
                - `Last_Sale`: Date of last sale
                - `Sales_Last_Week`: Number of sales in the last week
                - `Supplier`: Supplier name
                - `Cost_Price`: Cost price per unit
                - `Min_Stock_Level`: Minimum stock level before reorder
                - And more...
                
                **File Size Limit:** 10MB
                
                **Data Validation:**
                - No duplicate Item_IDs
                - No negative quantities or prices
                - No completely empty rows
                """)
                
        except Exception as e:
            logger.error(f"Error rendering upload instructions: {e}")
    
    def _update_progress(self, progress: int, status: str):
        """Update upload progress."""
        try:
            st.session_state[self.progress_key] = {
                "is_uploading": True,
                "progress": progress,
                "status": status
            }
            
        except Exception as e:
            logger.error(f"Error updating progress: {e}")
    
    def _reset_progress(self):
        """Reset upload progress."""
        try:
            st.session_state[self.progress_key] = {
                "is_uploading": False,
                "progress": 0,
                "status": "Ready"
            }
            
        except Exception as e:
            logger.error(f"Error resetting progress: {e}")
    
    def render_progress_bar(self):
        """Render upload progress bar."""
        try:
            progress_info = st.session_state.get(self.progress_key, {})
            
            if progress_info.get("is_uploading", False):
                progress = progress_info.get("progress", 0)
                status = progress_info.get("status", "Processing...")
                
                st.progress(progress / 100)
                st.caption(f"Status: {status}")
                
        except Exception as e:
            logger.error(f"Error rendering progress bar: {e}")
    
    def get_upload_history(self) -> List[Dict[str, Any]]:
        """Get upload history from session state."""
        try:
            return st.session_state.get("upload_history", [])
            
        except Exception as e:
            logger.error(f"Error getting upload history: {e}")
            return []
    
    def add_to_upload_history(self, result: UploadResult):
        """Add upload result to history."""
        try:
            if "upload_history" not in st.session_state:
                st.session_state["upload_history"] = []
            
            history_entry = {
                "file_name": result.file_name,
                "file_size": result.file_size,
                "upload_time": datetime.now().isoformat(),
                "success": result.success,
                "rows": len(result.data_frame) if result.data_frame is not None else 0
            }
            
            st.session_state["upload_history"].append(history_entry)
            
            # Keep only last 10 uploads
            if len(st.session_state["upload_history"]) > 10:
                st.session_state["upload_history"] = st.session_state["upload_history"][-10:]
                
        except Exception as e:
            logger.error(f"Error adding to upload history: {e}")
    
    def render_upload_history(self):
        """Render upload history."""
        try:
            history = self.get_upload_history()
            
            if not history:
                st.info("No upload history available")
                return
            
            with st.expander("📚 Upload History", expanded=False):
                for i, entry in enumerate(reversed(history[-5:]), 1):  # Show last 5
                    status = "✅" if entry["success"] else "❌"
                    st.write(f"{i}. {status} {entry['file_name']} ({entry['file_size']:,} bytes)")
                    
        except Exception as e:
            logger.error(f"Error rendering upload history: {e}")
    
    def get_uploader_stats(self) -> Dict[str, Any]:
        """Get file uploader statistics."""
        try:
            history = self.get_upload_history()
            
            total_uploads = len(history)
            successful_uploads = sum(1 for entry in history if entry["success"])
            total_size = sum(entry["file_size"] for entry in history)
            
            return {
                "total_uploads": total_uploads,
                "successful_uploads": successful_uploads,
                "failed_uploads": total_uploads - successful_uploads,
                "total_size_bytes": total_size,
                "average_size_bytes": total_size / max(total_uploads, 1),
                "allowed_types": self.allowed_types,
                "max_file_size_mb": self.max_file_size_bytes // (1024 * 1024)
            }
            
        except Exception as e:
            logger.error(f"Error getting uploader stats: {e}")
            return {"error": str(e)}
