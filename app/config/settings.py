"""
Configuration Settings - AISA Framework
Environment-based configuration management matching .env.example structure
"""

import os
from functools import lru_cache
from pathlib import Path
from typing import List, Optional, Dict, Any
from pydantic_settings import BaseSettings
from pydantic import Field, validator

class AISettings(BaseSettings):
    """AI Model Configuration"""
    
    # Anthropic Configuration
    anthropic_api_key: str = Field(default="", description="Anthropic API key for Claude")
    default_ai_model: str = Field(default="claude-3-5-sonnet-20241022", description="Default Claude model")
    max_tokens: int = Field(default=4096, description="Maximum tokens per request")
    temperature: float = Field(default=0.1, description="Model temperature")
    
    # LangSmith Configuration
    langsmith_api_key: Optional[str] = Field(default=None, description="LangSmith API key for tracing")
    langsmith_project: str = Field(default="aisa-framework", description="LangSmith project name")
    
    @validator('anthropic_api_key')
    def validate_anthropic_key(cls, v):
        if not v or v == "your-anthropic-api-key-here":
            print("⚠️ Warning: Anthropic API key not configured")
        return v

class APISettings(BaseSettings):
    """API Server Configuration"""
    
    # Server Settings
    api_host: str = Field(default="0.0.0.0", description="API server host")
    api_port: int = Field(default=8000, description="API server port")
    auto_reload: bool = Field(default=True, description="Auto-reload on code changes")
    debug: bool = Field(default=True, description="Enable debug mode")
    
    # CORS Settings
    enable_cors: bool = Field(default=True, description="Enable CORS middleware")
    cors_origins: str = Field(default="http://localhost:3000,http://localhost:8080", description="Allowed CORS origins")
    
    # API Documentation
    enable_api_docs: bool = Field(default=True, description="Enable API documentation endpoints")
    docs_url: str = Field(default="/docs", description="API documentation URL")
    redoc_url: str = Field(default="/redoc", description="ReDoc documentation URL")
    
    # Security
    require_api_key: bool = Field(default=False, description="Require API key for requests")
    api_key_header: str = Field(default="X-API-Key", description="API key header name")
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as list"""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

class DatabaseSettings(BaseSettings):
    """Database Configuration"""
    
    # Database Paths
    main_db_path: str = Field(default="./runtime/databases/main.db", description="Main SQLite database path")
    checkpoint_db_path: str = Field(default="./runtime/databases/checkpoints.db", description="LangGraph checkpoint database path")
    
    # Connection Settings
    db_connection_timeout: int = Field(default=30, description="Database connection timeout (seconds)")
    db_pool_size: int = Field(default=10, description="Database connection pool size")
    
    # Backup Settings
    enable_db_backups: bool = Field(default=True, description="Enable automatic database backups")
    backup_interval_hours: int = Field(default=24, description="Backup interval in hours")
    max_backup_files: int = Field(default=7, description="Maximum backup files to keep")

class FileSettings(BaseSettings):
    """File & Output Configuration"""
    
    # Output Paths
    output_base_path: str = Field(default="./generated_code", description="Base path for generated outputs")
    logs_path: str = Field(default="./runtime/logs", description="Logs directory path")
    temp_path: str = Field(default="./runtime/temp", description="Temporary files path")
    
    # Upload Settings
    upload_max_file_size: str = Field(default="50MB", description="Maximum file upload size")
    allowed_extensions: str = Field(default="pdf,png,jpg,jpeg,gif", description="Allowed file extensions")
    
    # File Retention
    cleanup_temp_files: bool = Field(default=True, description="Automatically cleanup temporary files")
    temp_file_max_age_hours: int = Field(default=24, description="Maximum age for temporary files (hours)")
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """Get allowed extensions as list"""
        return [ext.strip().lower() for ext in self.allowed_extensions.split(",") if ext.strip()]
    
    def get_upload_max_size_bytes(self) -> int:
        """Convert upload max size to bytes"""
        size_str = self.upload_max_file_size.upper()
        if size_str.endswith('MB'):
            return int(size_str[:-2]) * 1024 * 1024
        elif size_str.endswith('KB'):
            return int(size_str[:-2]) * 1024
        elif size_str.endswith('GB'):
            return int(size_str[:-2]) * 1024 * 1024 * 1024
        else:
            return int(size_str)  # Assume bytes

class AutomationSettings(BaseSettings):
    """Automation Engine Configuration"""
    
    # Workflow Settings
    max_retry_attempts: int = Field(default=3, description="Maximum retry attempts for failed workflows")
    default_timeout_seconds: int = Field(default=300, description="Default timeout for automation steps")
    
    # Agent Collaboration
    enable_agent_collaboration: bool = Field(default=True, description="Enable Agent2 ↔ Agent3 collaboration")
    max_collaboration_cycles: int = Field(default=3, description="Maximum collaboration cycles")
    collaboration_timeout_seconds: int = Field(default=120, description="Timeout for collaboration requests")
    
    # OCR Settings
    ocr_confidence_threshold: float = Field(default=0.7, description="Minimum OCR confidence threshold")
    ocr_preprocessing_mode: str = Field(default="general", description="OCR preprocessing mode")
    
    # Execution Environment
    create_venv_for_execution: bool = Field(default=True, description="Create virtual environment for script execution")
    cleanup_execution_env: bool = Field(default=True, description="Cleanup execution environment after completion")
    
    # Browser Settings (Web Automation)
    browser_headless: bool = Field(default=False, description="Run browsers in headless mode")
    browser_timeout: int = Field(default=30, description="Browser operation timeout (seconds)")
    
    # Mobile Settings (Mobile Automation)
    appium_server_url: str = Field(default="http://127.0.0.1:4723", description="Appium server URL")
    mobile_device_timeout: int = Field(default=60, description="Mobile device operation timeout (seconds)")

class LoggingSettings(BaseSettings):
    """Logging Configuration"""
    
    # Log Levels
    log_level: str = Field(default="INFO", description="Default log level")
    file_log_level: str = Field(default="DEBUG", description="File log level")
    
    # Log Files
    enable_file_logging: bool = Field(default=True, description="Enable logging to files")
    log_file_path: str = Field(default="./runtime/logs/aisa.log", description="Main log file path")
    error_log_path: str = Field(default="./runtime/logs/errors.log", description="Error log file path")
    
    # Log Rotation
    max_log_size_mb: int = Field(default=50, description="Maximum log file size in MB")
    max_log_files: int = Field(default=10, description="Maximum number of log files to keep")
    
    # Structured Logging
    enable_structured_logging: bool = Field(default=True, description="Enable structured JSON logging")
    include_request_id: bool = Field(default=True, description="Include request ID in logs")

class PerformanceSettings(BaseSettings):
    """Performance Configuration"""
    
    # Resource Limits
    max_concurrent_tasks: int = Field(default=5, description="Maximum concurrent automation tasks")
    max_memory_usage_mb: int = Field(default=2048, description="Maximum memory usage in MB")
    
    # Caching
    enable_caching: bool = Field(default=True, description="Enable response caching")
    cache_ttl_seconds: int = Field(default=3600, description="Cache TTL in seconds")
    
    # Monitoring
    enable_performance_monitoring: bool = Field(default=True, description="Enable performance monitoring")
    metrics_collection_interval: int = Field(default=60, description="Metrics collection interval (seconds)")

class DevelopmentSettings(BaseSettings):
    """Development & Testing Configuration"""
    
    # Test Configuration
    run_integration_tests: bool = Field(default=False, description="Run integration tests")
    test_data_path: str = Field(default="./tests/data", description="Test data directory path")
    mock_ai_responses: bool = Field(default=False, description="Mock AI responses for testing")
    
    # Development Features
    enable_hot_reload: bool = Field(default=True, description="Enable hot reload in development")
    enable_debug_logging: bool = Field(default=True, description="Enable verbose debug logging")
    development_mode: bool = Field(default=True, description="Enable development mode features")

class AISASettings(BaseSettings):
    """Main AISA Framework Configuration"""
    
    # Application Info
    app_name: str = Field(default="AISA Multi-Agent Framework", description="Application name")
    app_version: str = Field(default="2.0.0", description="Application version")
    environment: str = Field(default="development", description="Environment (development/staging/production)")
    
    # Component Settings
    ai: AISettings = Field(default_factory=AISettings)
    api: APISettings = Field(default_factory=APISettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    files: FileSettings = Field(default_factory=FileSettings)
    automation: AutomationSettings = Field(default_factory=AutomationSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    performance: PerformanceSettings = Field(default_factory=PerformanceSettings)
    development: DevelopmentSettings = Field(default_factory=DevelopmentSettings)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        env_nested_delimiter = "__"  # Allows AI__ANTHROPIC_API_KEY in .env
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields to prevent validation errors
    
    def get_database_url(self) -> str:
        """Get main database URL"""
        return f"sqlite:///{self.database.main_db_path}"
    
    def get_checkpoint_url(self) -> str:
        """Get checkpoint database URL"""
        return f"sqlite:///{self.database.checkpoint_db_path}"
    
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment.lower() == "production"
    
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.environment.lower() == "development"
    
    def validate_configuration(self) -> Dict[str, Any]:
        """Validate configuration and return status"""
        
        validation_results = {
            "valid": True,
            "warnings": [],
            "errors": [],
            "components_checked": []
        }
        
        # Check AI configuration
        validation_results["components_checked"].append("ai")
        if not self.ai.anthropic_api_key or self.ai.anthropic_api_key == "your-anthropic-api-key-here":
            validation_results["warnings"].append("Anthropic API key not configured - AI features will not work")
        
        # Check database paths
        validation_results["components_checked"].append("database")
        db_path = Path(self.database.main_db_path)
        if not db_path.parent.exists():
            validation_results["errors"].append(f"Database directory does not exist: {db_path.parent}")
        
        # Check output paths
        validation_results["components_checked"].append("files")
        output_path = Path(self.files.output_base_path)
        if not output_path.exists():
            try:
                output_path.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                validation_results["errors"].append(f"Cannot create output directory: {str(e)}")
        
        # Check log paths
        validation_results["components_checked"].append("logging")
        if self.logging.enable_file_logging:
            log_path = Path(self.logging.log_file_path)
            if not log_path.parent.exists():
                try:
                    log_path.parent.mkdir(parents=True, exist_ok=True)
                except Exception as e:
                    validation_results["warnings"].append(f"Cannot create log directory: {str(e)}")
        
        # Check performance settings
        validation_results["components_checked"].append("performance")
        if self.performance.max_concurrent_tasks > 10:
            validation_results["warnings"].append("High concurrent task limit may impact system performance")
        
        # Overall validation status
        if validation_results["errors"]:
            validation_results["valid"] = False
        
        return validation_results
    
    def create_directories(self):
        """Create necessary directories"""
        
        directories_to_create = [
            Path(self.database.main_db_path).parent,
            Path(self.database.checkpoint_db_path).parent,
            Path(self.files.output_base_path),
            Path(self.files.logs_path),
            Path(self.files.temp_path),
            Path(self.logging.log_file_path).parent
        ]
        
        created = []
        for directory in directories_to_create:
            try:
                directory.mkdir(parents=True, exist_ok=True)
                created.append(str(directory))
            except Exception as e:
                print(f"⚠️ Failed to create directory {directory}: {str(e)}")
        
        return created

# Global settings instance
_settings: Optional[AISASettings] = None

@lru_cache()
def get_settings() -> AISASettings:
    """Get cached settings instance"""
    
    global _settings
    if _settings is None:
        _settings = AISASettings()
        
        # Create directories on first load
        _settings.create_directories()
        
        # Validate configuration
        validation = _settings.validate_configuration()
        if not validation["valid"]:
            print("⚠️ Configuration validation failed:")
            for error in validation["errors"]:
                print(f"   ❌ {error}")
        
        if validation["warnings"]:
            print("⚠️ Configuration warnings:")
            for warning in validation["warnings"]:
                print(f"   ⚠️ {warning}")
    
    return _settings

def reload_settings():
    """Reload settings (clears cache)"""
    global _settings
    _settings = None
    get_settings.cache_clear()
    return get_settings()

# Convenience functions for common settings
def get_ai_settings() -> AISettings:
    """Get AI settings"""
    return get_settings().ai

def get_database_settings() -> DatabaseSettings:
    """Get database settings"""
    return get_settings().database

def get_api_settings() -> APISettings:
    """Get API settings"""
    return get_settings().api

def get_automation_settings() -> AutomationSettings:
    """Get automation settings"""
    return get_settings().automation

# Legacy compatibility functions for existing code
def get_anthropic_api_key() -> str:
    """Get Anthropic API key (legacy compatibility)"""
    return get_settings().ai.anthropic_api_key

def get_database_url() -> str:
    """Get database URL (legacy compatibility)"""
    return get_settings().get_database_url()

def get_checkpoint_db_url() -> str:
    """Get checkpoint database URL (legacy compatibility)"""
    return get_settings().get_checkpoint_url()

if __name__ == "__main__":
    # Configuration validation and testing
    print("🔧 AISA Configuration Validation")
    print("=" * 40)
    
    settings = get_settings()
    
    print(f"Application: {settings.app_name} v{settings.app_version}")
    print(f"Environment: {settings.environment}")
    print(f"Debug: {settings.api.debug}")
    
    # Validate configuration
    validation = settings.validate_configuration()
    
    print(f"\n✅ Configuration Valid: {validation['valid']}")
    print(f"📋 Components Checked: {len(validation['components_checked'])}")
    
    if validation["warnings"]:
        print(f"\n⚠️ Warnings ({len(validation['warnings'])}):")
        for warning in validation["warnings"]:
            print(f"   • {warning}")
    
    if validation["errors"]:
        print(f"\n❌ Errors ({len(validation['errors'])}):")
        for error in validation["errors"]:
            print(f"   • {error}")
    
    print(f"\n🗄️ Database URL: {settings.get_database_url()}")
    print(f"🔄 Checkpoint URL: {settings.get_checkpoint_url()}")
    print(f"🌐 API Endpoint: http://{settings.api.api_host}:{settings.api.api_port}")
    print(f"📁 Output Path: {settings.files.output_base_path}")
    
    print("\n" + "=" * 40)
    print("✅ Configuration validation completed!")