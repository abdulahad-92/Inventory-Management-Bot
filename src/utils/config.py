"""
Configuration Management Module

This module handles application configuration, environment variables,
and store-specific settings management.
"""

from typing import Dict, List, Optional, Any, Union
import logging
import os
import json
from datetime import datetime
from dataclasses import dataclass, asdict
from pathlib import Path
import yaml

logger = logging.getLogger(__name__)

@dataclass
class DatabaseConfig:
    """Database configuration settings."""
    host: str = "localhost"
    port: int = 5432
    name: str = "inventory_db"
    user: str = "postgres"
    password: str = ""
    ssl_mode: str = "prefer"

@dataclass
class OllamaConfig:
    """Ollama configuration settings."""
    base_url: str = "http://localhost:11434"
    default_model: str = "tinyllama"
    timeout: int = 30
    max_tokens: int = 2000
    temperature: float = 0.7
    top_p: float = 0.9

@dataclass
class StreamlitConfig:
    """Streamlit configuration settings."""
    page_title: str = "Enhanced Inventory Bot"
    page_icon: str = "📊"
    layout: str = "wide"
    sidebar_state: str = "expanded"
    theme: str = "dark"

@dataclass
class LoggingConfig:
    """Logging configuration settings."""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file_path: str = "./logs/app.log"
    max_file_size: int = 10485760  # 10MB
    backup_count: int = 5

@dataclass
class SecurityConfig:
    """Security configuration settings."""
    secret_key: str = ""
    allowed_hosts: List[str] = None
    cors_origins: List[str] = None
    max_file_size_mb: int = 10
    allowed_file_types: List[str] = None
    
    def __post_init__(self):
        if self.allowed_hosts is None:
            self.allowed_hosts = ["localhost", "127.0.0.1"]
        if self.cors_origins is None:
            self.cors_origins = ["http://localhost:8501"]
        if self.allowed_file_types is None:
            self.allowed_file_types = [".xlsx", ".xls", ".csv"]

@dataclass
class AppConfig:
    """Main application configuration."""
    app_name: str = "Enhanced Inventory Bot"
    version: str = "1.0.0"
    debug: bool = False
    environment: str = "development"
    
    # Sub-configurations
    database: DatabaseConfig = None
    ollama: OllamaConfig = None
    streamlit: StreamlitConfig = None
    logging: LoggingConfig = None
    security: SecurityConfig = None
    
    def __post_init__(self):
        if self.database is None:
            self.database = DatabaseConfig()
        if self.ollama is None:
            self.ollama = OllamaConfig()
        if self.streamlit is None:
            self.streamlit = StreamlitConfig()
        if self.logging is None:
            self.logging = LoggingConfig()
        if self.security is None:
            self.security = SecurityConfig()

class Config:
    """
    Configuration management class.
    
    Handles loading, saving, and managing application configuration
    from various sources (environment variables, config files, etc.).
    """
    
    def __init__(self, config_file: str = "config.yaml"):
        """
        Initialize configuration manager.
        
        Args:
            config_file: Path to configuration file
        """
        self.config_file = config_file
        self.config = AppConfig()
        self.store_configs: Dict[str, Dict[str, Any]] = {}
        
        # Load configuration
        self._load_config()
    
    def _load_config(self):
        """Load configuration from file and environment variables."""
        try:
            # Load from YAML file if it exists
            if os.path.exists(self.config_file):
                self._load_from_yaml()
            
            # Override with environment variables
            self._load_from_environment()
            
            # Load store-specific configurations
            self._load_store_configs()
            
            logger.info("Configuration loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            # Use default configuration
            self.config = AppConfig()
    
    def _load_from_yaml(self):
        """Load configuration from YAML file."""
        try:
            with open(self.config_file, 'r') as f:
                yaml_config = yaml.safe_load(f)
            
            # Update configuration with YAML data
            if yaml_config:
                self._update_config_from_dict(self.config, yaml_config)
                
        except Exception as e:
            logger.error(f"Error loading YAML configuration: {e}")
    
    def _load_from_environment(self):
        """Load configuration from environment variables."""
        try:
            # App settings
            self.config.app_name = os.getenv("APP_NAME", self.config.app_name)
            self.config.version = os.getenv("APP_VERSION", self.config.version)
            self.config.debug = os.getenv("DEBUG", "false").lower() == "true"
            self.config.environment = os.getenv("ENVIRONMENT", self.config.environment)
            
            # Database settings
            self.config.database.host = os.getenv("DB_HOST", self.config.database.host)
            self.config.database.port = int(os.getenv("DB_PORT", self.config.database.port))
            self.config.database.name = os.getenv("DB_NAME", self.config.database.name)
            self.config.database.user = os.getenv("DB_USER", self.config.database.user)
            self.config.database.password = os.getenv("DB_PASSWORD", self.config.database.password)
            
            # Ollama settings
            self.config.ollama.base_url = os.getenv("OLLAMA_URL", self.config.ollama.base_url)
            self.config.ollama.default_model = os.getenv("OLLAMA_MODEL", self.config.ollama.default_model)
            self.config.ollama.timeout = int(os.getenv("OLLAMA_TIMEOUT", self.config.ollama.timeout))
            
            # Security settings
            self.config.security.secret_key = os.getenv("SECRET_KEY", self.config.security.secret_key)
            
            # Logging settings
            self.config.logging.level = os.getenv("LOG_LEVEL", self.config.logging.level)
            self.config.logging.file_path = os.getenv("LOG_FILE", self.config.logging.file_path)
            
        except Exception as e:
            logger.error(f"Error loading environment configuration: {e}")
    
    def _load_store_configs(self):
        """Load store-specific configurations."""
        try:
            stores_dir = Path("./data/stores")
            if stores_dir.exists():
                for store_dir in stores_dir.iterdir():
                    if store_dir.is_dir():
                        config_file = store_dir / "config" / "store_config.json"
                        if config_file.exists():
                            with open(config_file, 'r') as f:
                                store_config = json.load(f)
                                self.store_configs[store_dir.name] = store_config
                                
        except Exception as e:
            logger.error(f"Error loading store configurations: {e}")
    
    def _update_config_from_dict(self, config_obj, config_dict: Dict[str, Any]):
        """Update configuration object from dictionary."""
        try:
            for key, value in config_dict.items():
                if hasattr(config_obj, key):
                    if isinstance(value, dict) and hasattr(getattr(config_obj, key), '__dict__'):
                        # Update sub-configuration
                        sub_config = getattr(config_obj, key)
                        self._update_config_from_dict(sub_config, value)
                    else:
                        # Update simple attribute
                        setattr(config_obj, key, value)
                        
        except Exception as e:
            logger.error(f"Error updating configuration from dict: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key.
        
        Args:
            key: Configuration key (supports dot notation for nested keys)
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        try:
            keys = key.split('.')
            value = self.config
            
            for k in keys:
                if hasattr(value, k):
                    value = getattr(value, k)
                else:
                    return default
            
            return value
            
        except Exception as e:
            logger.error(f"Error getting configuration value for key '{key}': {e}")
            return default
    
    def set(self, key: str, value: Any) -> bool:
        """
        Set configuration value by key.
        
        Args:
            key: Configuration key (supports dot notation for nested keys)
            value: Value to set
            
        Returns:
            True if successful, False otherwise
        """
        try:
            keys = key.split('.')
            config_obj = self.config
            
            # Navigate to parent object
            for k in keys[:-1]:
                if hasattr(config_obj, k):
                    config_obj = getattr(config_obj, k)
                else:
                    return False
            
            # Set the value
            setattr(config_obj, keys[-1], value)
            return True
            
        except Exception as e:
            logger.error(f"Error setting configuration value for key '{key}': {e}")
            return False
    
    def get_store_config(self, store_id: str) -> Dict[str, Any]:
        """
        Get store-specific configuration.
        
        Args:
            store_id: Store identifier
            
        Returns:
            Store configuration dictionary
        """
        return self.store_configs.get(store_id, {})
    
    def set_store_config(self, store_id: str, config: Dict[str, Any]) -> bool:
        """
        Set store-specific configuration.
        
        Args:
            store_id: Store identifier
            config: Configuration dictionary
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.store_configs[store_id] = config
            
            # Save to file
            store_dir = Path(f"./data/stores/{store_id}")
            store_dir.mkdir(parents=True, exist_ok=True)
            
            config_file = store_dir / "config" / "store_config.json"
            config_file.parent.mkdir(exist_ok=True)
            
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            return True
            
        except Exception as e:
            logger.error(f"Error setting store configuration: {e}")
            return False
    
    def save_config(self) -> bool:
        """
        Save current configuration to file.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Convert to dictionary
            config_dict = asdict(self.config)
            
            # Save to YAML file
            with open(self.config_file, 'w') as f:
                yaml.dump(config_dict, f, default_flow_style=False, indent=2)
            
            logger.info("Configuration saved successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error saving configuration: {e}")
            return False
    
    def reload_config(self) -> bool:
        """
        Reload configuration from file.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self._load_config()
            logger.info("Configuration reloaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error reloading configuration: {e}")
            return False
    
    def get_all_config(self) -> Dict[str, Any]:
        """
        Get all configuration as dictionary.
        
        Returns:
            Complete configuration dictionary
        """
        try:
            return asdict(self.config)
            
        except Exception as e:
            logger.error(f"Error getting all configuration: {e}")
            return {}
    
    def validate_config(self) -> List[str]:
        """
        Validate current configuration.
        
        Returns:
            List of validation errors
        """
        errors = []
        
        try:
            # Validate required settings
            if not self.config.security.secret_key:
                errors.append("Secret key is required for security")
            
            if not self.config.ollama.base_url:
                errors.append("Ollama base URL is required")
            
            if not self.config.database.host:
                errors.append("Database host is required")
            
            # Validate numeric values
            if self.config.ollama.timeout <= 0:
                errors.append("Ollama timeout must be positive")
            
            if self.config.ollama.max_tokens <= 0:
                errors.append("Ollama max tokens must be positive")
            
            if not 0 <= self.config.ollama.temperature <= 2:
                errors.append("Ollama temperature must be between 0 and 2")
            
            if not 0 <= self.config.ollama.top_p <= 1:
                errors.append("Ollama top_p must be between 0 and 1")
            
            # Validate file paths
            if self.config.logging.file_path:
                log_dir = Path(self.config.logging.file_path).parent
                if not log_dir.exists():
                    try:
                        log_dir.mkdir(parents=True, exist_ok=True)
                    except Exception as e:
                        errors.append(f"Cannot create log directory: {e}")
            
        except Exception as e:
            logger.error(f"Error validating configuration: {e}")
            errors.append(f"Configuration validation error: {e}")
        
        return errors
    
    def get_environment_info(self) -> Dict[str, Any]:
        """
        Get environment information.
        
        Returns:
            Environment information dictionary
        """
        try:
            return {
                "app_name": self.config.app_name,
                "version": self.config.version,
                "environment": self.config.environment,
                "debug": self.config.debug,
                "python_version": os.sys.version,
                "config_file": self.config_file,
                "config_loaded": True,
                "store_configs_count": len(self.store_configs)
            }
            
        except Exception as e:
            logger.error(f"Error getting environment info: {e}")
            return {"error": str(e)}
    
    def create_default_config(self) -> bool:
        """
        Create default configuration file.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create default configuration
            default_config = AppConfig()
            
            # Convert to dictionary and save
            config_dict = asdict(default_config)
            
            with open(self.config_file, 'w') as f:
                yaml.dump(config_dict, f, default_flow_style=False, indent=2)
            
            logger.info(f"Default configuration created: {self.config_file}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating default configuration: {e}")
            return False
    
    def export_config(self, file_path: str) -> bool:
        """
        Export configuration to file.
        
        Args:
            file_path: Path to export file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            config_dict = asdict(self.config)
            
            with open(file_path, 'w') as f:
                yaml.dump(config_dict, f, default_flow_style=False, indent=2)
            
            logger.info(f"Configuration exported to: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error exporting configuration: {e}")
            return False
    
    def import_config(self, file_path: str) -> bool:
        """
        Import configuration from file.
        
        Args:
            file_path: Path to import file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(file_path, 'r') as f:
                imported_config = yaml.safe_load(f)
            
            # Update current configuration
            self._update_config_from_dict(self.config, imported_config)
            
            logger.info(f"Configuration imported from: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error importing configuration: {e}")
            return False
