"""
AISA Multi-Agent Automation Framework
Main package initialization
"""

__version__ = "2.0.0"
__author__ = "AISA Development Team"
__description__ = "LangGraph-powered multi-agent automation with intelligent orchestration"

# Package metadata
__title__ = "aisa-framework"
__email__ = "team@aisa-framework.com"
__url__ = "https://github.com/aisa-framework/aisa-multi-agent"
__license__ = "MIT"

# Core imports for easy access
from .config.settings import get_settings, AISASettings
from .database.database_manager import DatabaseManager
from .workflow.state_manager import AutomationWorkflowState, create_initial_state
from .workflow.graph_builder import create_aisa_workflow

# Version info
VERSION_INFO = {
    "version": __version__,
    "build": "stable",
    "python_requires": ">=3.11",
    "features": [
        "Multi-Agent Workflow Orchestration",
        "Real Agent Implementations with @tool decorators",
        "LangGraph State Management with Checkpoints",
        "Agent2 ↔ Agent3 Collaboration",
        "SQLite Database Integration",
        "Sequential Task Management",
        "Output Structure Management",
        "Web & Mobile Automation Support",
        "OCR Integration & Validation",
        "Real-time Monitoring & Health Checks",
        "PDF Processing and UI Detection",
        "Automatic Code Generation",
        "Environment Setup and Testing"
    ],
    "supported_platforms": ["web", "mobile", "auto-detect"],
    "ai_models": ["claude-3-5-sonnet-20241022"],
    "databases": ["SQLite"],
    "automation_engines": ["Playwright", "Appium"]
}

def get_version_info():
    """Get detailed version information"""
    return VERSION_INFO

def check_system_requirements():
    """Check if system meets minimum requirements"""
    import sys
    
    requirements = {
        "python_version": sys.version_info >= (3, 11),
        "required_modules": []
    }
    
    # Check for required modules
    required_modules = [
        ("fastapi", "FastAPI web framework"),
        ("langgraph", "LangGraph workflow engine"),
        ("anthropic", "Anthropic AI client"),
        ("aiosqlite", "Async SQLite support"),
        ("PIL", "Python Imaging Library")
    ]
    
    for module_name, description in required_modules:
        try:
            __import__(module_name)
            requirements["required_modules"].append({
                "module": module_name,
                "description": description,
                "available": True
            })
        except ImportError:
            requirements["required_modules"].append({
                "module": module_name,
                "description": description,
                "available": False
            })
    
    return requirements

# Initialize logging on import
import logging
logging.getLogger(__name__).info(f"AISA Framework v{__version__} initialized")