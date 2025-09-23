# 🏗️ AISA Multi-Agent Framework - Complete Project Structure

## 📁 Directory Structure

```
aisa_framework/
├── README.md                             # Project documentation
├── requirements.txt                      # Python 3.11.7 dependencies
├── docker-compose.yml                   # Container orchestration
├── .env                                 # Environment variables
├── .gitignore                           # Git ignore rules
├── 
├── app/                                 # Main application directory
│   ├── __init__.py
│   ├── main.py                          # FastAPI application entry point
│   │
│   ├── agents/                          # Agent implementations
│   │   ├── __init__.py
│   │   ├── base_agent.py               # Base agent interface
│   │   ├── supervisor_agent.py         # Intelligent supervisor with routing
│   │   ├── agent1_blueprint.py         # Document analysis & UI detection
│   │   ├── agent2_code_generator.py    # Code generation with collaboration
│   │   ├── agent3_tester_executor.py   # Testing & execution environment
│   │   └── agent4_results_generator.py # Results analysis & reporting
│   │
│   ├── tools/                          # LangGraph @tool implementations
│   │   ├── __init__.py
│   │   ├── tool_registry.py            # Tool management & access control
│   │   ├── shared_tools.py             # Cross-agent shared tools
│   │   ├── blueprint_tools.py          # Agent1 specific tools
│   │   ├── code_generation_tools.py    # Agent2 specific tools
│   │   ├── testing_tools.py            # Agent3 specific tools
│   │   ├── results_tools.py            # Agent4 specific tools
│   │   └── collaboration_tools.py      # Agent2 ↔ Agent3 communication tools
│   │
│   ├── workflow/                       # LangGraph workflow management
│   │   ├── __init__.py
│   │   ├── state_manager.py            # AutomationWorkflowState definition
│   │   ├── graph_builder.py            # LangGraph construction & compilation
│   │   ├── routing_logic.py            # Supervisor routing decisions
│   │   ├── collaboration_manager.py    # Agent2 ↔ Agent3 coordination
│   │   └── checkpoint_manager.py       # State persistence & recovery
│   │
│   ├── database/                       # Database management
│   │   ├── __init__.py
│   │   ├── database_manager.py         # Enhanced SQLite operations
│   │   ├── task_generator.py           # Sequential task ID generation
│   │   ├── models.py                   # SQLAlchemy ORM models
│   │   ├── migrations/                 # Database schema migrations
│   │   │   ├── __init__.py
│   │   │   ├── 001_initial_schema.py
│   │   │   ├── 002_langgraph_tables.py
│   │   │   └── 003_collaboration_tables.py
│   │   └── schemas/                    # Database table schemas
│   │       ├── __init__.py
│   │       ├── core_tables.sql
│   │       ├── langgraph_tables.sql
│   │       └── collaboration_tables.sql
│   │
│   ├── drivers/                        # Automation driver implementations
│   │   ├── __init__.py
│   │   ├── base_driver.py             # Base driver interface
│   │   ├── playwright_driver.py        # Web automation (with stealth mode)
│   │   ├── appium_driver.py           # Mobile automation (Android/iOS)
│   │   ├── driver_factory.py          # Driver selection & configuration
│   │   └── driver_configs/            # Driver configuration templates
│   │       ├── web_config.json
│   │       └── mobile_config.json
│   │
│   ├── utils/                          # Utility modules
│   │   ├── __init__.py
│   │   ├── output_structure_manager.py # File organization & output structure
│   │   ├── terminal_manager.py         # Process execution & environment setup
│   │   ├── ocr_processor.py           # OCR analysis & validation
│   │   ├── pdf_processor.py           # PDF parsing & screenshot extraction
│   │   ├── monitoring.py              # Performance monitoring & logging
│   │   └── error_handler.py           # Error handling & recovery
│   │
│   ├── ai_models/                      # AI model integrations
│   │   ├── __init__.py
│   │   ├── anthropic_client.py        # Claude Sonnet 4 integration
│   │   ├── model_factory.py           # Model selection & configuration
│   │   └── prompt_templates.py        # Standardized prompts for agents
│   │
│   └── config/                        # Configuration management
│       ├── __init__.py
│       ├── settings.py                # Application settings
│       ├── logging_config.py          # Logging configuration
│       └── model_config.py            # AI model configurations
│
├── generated_code/                     # Task output directory
│   └── {seq_no}/                      # Sequential task directories
│       ├── agent1/                    # Blueprint & UI analysis
│       │   ├── blueprint.json
│       │   ├── ui_elements.json
│       │   └── ocr_analysis.json
│       ├── agent2/                    # Code generation & configuration
│       │   ├── automation_script.py
│       │   ├── requirements.txt
│       │   ├── config.json
│       │   └── ocr_templates/
│       ├── agent3/                    # Testing & execution
│       │   └── testing/
│       │       ├── venv/
│       │       ├── execution_logs.json
│       │       ├── screenshots/
│       │       └── test_results.json
│       ├── agent4/                    # Final reports & analysis
│       │   ├── final_report.md
│       │   ├── confidence_analysis.json
│       │   └── performance_dashboard.html
│       ├── conversation.json          # Agent communication log
│       ├── workflow_summary.json      # Complete workflow metadata
│       └── task_export.sqlite         # Task-specific database export
│
├── runtime/                           # Runtime data & persistence
│   ├── databases/                     # Database files
│   │   ├── main.db                    # Primary application database
│   │   └── checkpoints.db             # LangGraph checkpoints
│   ├── logs/                         # Application logs
│   │   ├── app_YYYYMMDD.log
│   │   ├── agents_YYYYMMDD.log
│   │   └── workflow_YYYYMMDD.log
│   ├── temp/                         # Temporary files
│   └── cache/                        # Cache directory
│
├── tests/                            # Test suite
│   ├── __init__.py
│   ├── conftest.py                   # Pytest configuration
│   ├── test_agents/
│   │   ├── __init__.py
│   │   ├── test_supervisor.py
│   │   ├── test_agent1_blueprint.py
│   │   ├── test_agent2_code_generator.py
│   │   ├── test_agent3_executor.py
│   │   └── test_agent4_results.py
│   ├── test_tools/
│   │   ├── __init__.py
│   │   ├── test_blueprint_tools.py
│   │   ├── test_code_tools.py
│   │   ├── test_testing_tools.py
│   │   └── test_collaboration_tools.py
│   ├── test_workflow/
│   │   ├── __init__.py
│   │   ├── test_state_management.py
│   │   ├── test_graph_builder.py
│   │   └── test_routing_logic.py
│   └── test_integration/
│       ├── __init__.py
│       ├── test_full_workflow.py
│       └── test_collaboration_flow.py
│
├── docs/                             # Documentation
│   ├── implementation_phases.md       # Phase-by-phase implementation guide
│   ├── api_documentation.md          # API endpoints documentation
│   ├── agent_specifications.md       # Agent behavior specifications
│   ├── tool_documentation.md         # Tool usage & integration guide
│   └── deployment_guide.md           # Production deployment guide
│
├── scripts/                          # Utility scripts
│   ├── setup_environment.py         # Environment setup automation
│   ├── database_migration.py        # Database migration utility
│   ├── test_runner.py               # Comprehensive test runner
│   └── performance_benchmark.py     # Performance testing utility
│
└── docker/                          # Docker configuration
    ├── Dockerfile                   # Application container
    ├── docker-compose.development.yml # Development environment
    ├── docker-compose.production.yml  # Production environment
    └── init_scripts/               # Container initialization
        ├── setup_database.py
        └── install_drivers.sh
```

## 🎯 Key Architecture Principles

### **1. Modular Design**
- Each agent is independently deployable and testable
- Tools are modular and can be shared or agent-specific
- Database operations are centralized through database_manager
- Drivers are abstracted through factory pattern

### **2. LangGraph Integration**
- Complete workflow orchestration through StateGraph
- @tool decorators for all agent operations
- State persistence through SqliteSaver checkpoints
- Conditional routing with supervisor intelligence

### **3. Database-Centric Approach**
- All operations logged to SQLite with comprehensive tracking
- Sequential task numbering with generated_code/{seq_no}/ structure
- Agent communication history and collaboration tracking
- Performance metrics and confidence analysis storage

### **4. Production-Ready Features**
- Comprehensive error handling and recovery
- Real-time monitoring and health checks
- Scalable output structure management
- Docker containerization support
- Extensive test coverage

### **5. Agent Collaboration Architecture**
- Supervisor: Intelligent routing with quality gates
- Agent1: Document analysis → Blueprint generation
- Agent2: Code generation → Collaboration response capability
- Agent3: Testing/execution → Collaboration request capability  
- Agent4: Results analysis → Comprehensive reporting

### **6. Tool System Architecture**
```python
# Tool Access Pattern
@tool
async def tool_name(
    task_id: Annotated[int, "Task ID for database logging"],
    seq_no: Annotated[int, "Sequential task number"],
    specific_params: Annotated[Type, "Parameter description"]
) -> Annotated[ReturnType, "Return value description"]:
    """Tool functionality with database integration"""
    # Implementation with database logging
    pass
```

### **7. State Management**
```python
class AutomationWorkflowState(MessagesState):
    # Core task information
    task_id: int
    seq_no: int
    platform: str  # 'web', 'mobile', 'auto-detect'
    
    # Agent outputs (preserved across transitions)
    blueprint: Optional[Dict[str, Any]] = None
    generated_code: Optional[Dict[str, Any]] = None
    test_results: Optional[Dict[str, Any]] = None
    final_reports: Optional[Dict[str, Any]] = None
    
    # Collaboration tracking
    collaboration_history: List[Dict] = []
    agent_reviews: Dict[str, Dict] = {}
    supervisor_decisions: List[Dict] = []
```

This structure provides a solid foundation for the complete AISA multi-agent automation framework with proper separation of concerns, comprehensive database integration, and production-ready architecture.