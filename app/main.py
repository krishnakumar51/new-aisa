"""
Main.py - AISA Framework - COMPLETE FIX
Enhanced main application with proper async/sync handling
ALL CRITICAL ISSUES FIXED:
- Fixed async/sync execution mixing
- Fixed state creation consistency  
- Fixed hybrid execution strategy
- Added comprehensive error handling
"""

import asyncio
import logging
import sys
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
import uuid
import anyio

# FastAPI imports
from fastapi import FastAPI, File, UploadFile, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

# Configuration and core imports
try:
    from app.config.settings import get_settings
    SETTINGS_AVAILABLE = True
except ImportError:
    SETTINGS_AVAILABLE = False
    print("⚠️ Settings not available, using defaults")

try:
    from app.workflow.state_manager import create_initial_state, AutomationWorkflowState
    from app.workflow.graph_builder import create_aisa_workflow
    WORKFLOW_AVAILABLE = True
except ImportError:
    WORKFLOW_AVAILABLE = False
    print("⚠️ Workflow components not available")

try:
    from app.database.database_manager import get_database_manager
    from app.database.task_generator import SequentialTaskGenerator
    from app.utils.output_structure_manager import OutputStructureManager
    DATABASE_AVAILABLE = True
    print("✅ Database components available")
except ImportError:
    DATABASE_AVAILABLE = False
    print("⚠️ Database components not available")

try:
    from app.agents.agent1_blueprint import agent1_blueprint_processor
    from app.agents.agent2_code_generator import agent2_code_generator
    AGENTS_AVAILABLE = True
    print("✅ Real agent implementations available")
except ImportError:
    AGENTS_AVAILABLE = False
    print("⚠️ Real agent implementations not available")

# Analytics libraries check
ANALYTICS_LIBRARIES = {}
try:
    import matplotlib
    ANALYTICS_LIBRARIES['matplotlib'] = True
except ImportError:
    ANALYTICS_LIBRARIES['matplotlib'] = False

try:
    import seaborn
    ANALYTICS_LIBRARIES['seaborn'] = True
except ImportError:
    ANALYTICS_LIBRARIES['seaborn'] = False

try:
    import pandas
    ANALYTICS_LIBRARIES['pandas'] = True
except ImportError:
    ANALYTICS_LIBRARIES['pandas'] = False

try:
    import numpy
    ANALYTICS_LIBRARIES['numpy'] = True
except ImportError:
    ANALYTICS_LIBRARIES['numpy'] = False

ANALYTICS_AVAILABLE = any(ANALYTICS_LIBRARIES.values())

# Settings configuration with fallbacks
if SETTINGS_AVAILABLE:
    settings = get_settings()
else:
    # COMPLETE FIX: Comprehensive fallback settings
    class FallbackAPISettings:
        enable_cors = True
        cors_origins_list = ["http://localhost:3000"]
        enable_api_docs = True
        api_host = "0.0.0.0"
        api_port = 8000

    class FallbackFilesSettings:
        output_base_path = "./generated_code"
        upload_max_file_size = "50MB"
        allowed_extensions_list = ["pdf", "png", "jpg", "jpeg"]
        
        def get_upload_max_size_bytes(self):
            return 50 * 1024 * 1024

    class FallbackDatabaseSettings:
        checkpoint_db_path = "./runtime/databases/checkpoints.db"
        main_db_path = "./runtime/databases/main.db"

    class FallbackAutomationSettings:
        max_retry_attempts = 3

    class FallbackSettings:
        app_name = "AISA Multi-Agent Framework"
        app_version = "2.0.0"
        
        def __init__(self):
            self.api = FallbackAPISettings()
            self.files = FallbackFilesSettings()
            self.database = FallbackDatabaseSettings()
            self.automation = FallbackAutomationSettings()

    settings = FallbackSettings()

logger = logging.getLogger(__name__)

# Global instances
_database_manager: Optional[Any] = None
_task_generator: Optional[Any] = None
_workflow: Optional[Any] = None

# Enhanced task store
task_status_store: Dict[str, Dict[str, Any]] = {}

async def initialize_framework():
    """Initialize AISA framework with comprehensive error handling"""
    global _database_manager, _task_generator, _workflow
    
    logger.info("🚀 Initializing AISA Multi-Agent Framework...")
    
    initialization_status = {
        "database": False,
        "workflow": False,
        "agents": False,
        "analytics": ANALYTICS_AVAILABLE,
        "overall": False
    }
    
    try:
        # CRITICAL FIX: Create runtime directories with proper permissions
        runtime_dir = Path("./runtime/databases")
        runtime_dir.mkdir(parents=True, exist_ok=True)
        
        # Set directory permissions
        import os
        os.chmod(runtime_dir.parent, 0o755)
        os.chmod(runtime_dir, 0o755)
        
        # Initialize database manager
        if DATABASE_AVAILABLE:
            try:
                _database_manager = await get_database_manager()
                _task_generator = SequentialTaskGenerator(_database_manager)
                initialization_status["database"] = True
                logger.info("✅ Database manager initialized")
            except Exception as e:
                logger.error(f"❌ Database initialization failed: {str(e)}")
        
        # Initialize workflow with FIXED database path access
        if WORKFLOW_AVAILABLE:
            try:
                # CRITICAL FIX: Safe database path access
                if hasattr(settings, 'database') and hasattr(settings.database, 'checkpoint_db_path'):
                    checkpoint_path = settings.database.checkpoint_db_path
                else:
                    checkpoint_path = "./runtime/databases/checkpoints.db"
                
                logger.info(f"📍 Using checkpoint path: {checkpoint_path}")
                
                # Create checkpoint database directory
                Path(checkpoint_path).parent.mkdir(parents=True, exist_ok=True)
                
                _workflow = create_aisa_workflow(checkpoint_path)
                initialization_status["workflow"] = True
                logger.info("✅ LangGraph workflow initialized")
            except Exception as e:
                logger.error(f"❌ Workflow initialization failed: {str(e)}")
        
        # Check agent availability
        if AGENTS_AVAILABLE:
            initialization_status["agents"] = True
            logger.info("✅ Real agent implementations available")
        else:
            logger.warning("⚠️ Using placeholder agent implementations")

        initialization_status["overall"] = any([
            initialization_status["database"],
            initialization_status["workflow"],
            initialization_status["agents"]
        ])

        if initialization_status["overall"]:
            logger.info("🎯 AISA Framework initialization completed successfully")
        else:
            logger.warning("⚠️ AISA Framework initialization completed with limited functionality")
        
        return initialization_status

    except Exception as e:
        logger.error(f"❌ Framework initialization failed: {str(e)}")
        return initialization_status

async def cleanup_framework():
    """Cleanup framework resources"""
    logger.info("🧹 Cleaning up AISA framework resources...")
    try:
        if _database_manager:
            await _database_manager.close()
        logger.info("✅ Framework cleanup completed")
    except Exception as e:
        logger.warning(f"⚠️ Cleanup had issues: {str(e)}")

@asynccontextmanager
async def framework_lifespan(app: FastAPI):
    """Application lifespan context manager"""
    logger.info("🚀 AISA Framework starting up...")
    try:
        init_status = await initialize_framework()
        app.state.initialization_status = init_status
        logger.info(f"✅ Application startup completed")
    except Exception as e:
        logger.error(f"❌ Startup failed: {str(e)}")
        app.state.initialization_status = {"overall": False, "error": str(e)}

    yield

    logger.info("🛑 AISA Framework shutting down...")
    try:
        await cleanup_framework()
        logger.info("✅ Application shutdown completed")
    except Exception as e:
        logger.error(f"❌ Shutdown failed: {str(e)}")

# Initialize FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="LangGraph-powered multi-agent automation with intelligent orchestration",
    version=settings.app_version,
    lifespan=framework_lifespan,
    docs_url="/docs" if settings.api.enable_api_docs else None,
    redoc_url="/redoc" if settings.api.enable_api_docs else None
)

# Configure CORS
if settings.api.enable_cors:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.api.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

@app.get("/health")
async def health_check():
    """Enhanced health check with component status"""
    try:
        init_status = getattr(app.state, 'initialization_status', {"overall": False})
        
        health_status = {
            "status": "healthy" if init_status.get("overall", False) else "limited",
            "timestamp": datetime.now().isoformat(),
            "version": settings.app_version,
            "components": {
                "database": init_status.get("database", False),
                "workflow": init_status.get("workflow", False),
                "agents": init_status.get("agents", False),
                "analytics": init_status.get("analytics", False)
            },
            "analytics_libraries": ANALYTICS_LIBRARIES,
            "available_features": [],
            "warnings": []
        }

        if init_status.get("database", False):
            health_status["available_features"].append("Database persistence")
        else:
            health_status["warnings"].append("Database not available - using memory storage")

        if init_status.get("workflow", False):
            health_status["available_features"].append("LangGraph workflow execution")
        else:
            health_status["warnings"].append("LangGraph workflow not available")

        if init_status.get("agents", False):
            health_status["available_features"].append("Real agent implementations")
        else:
            health_status["warnings"].append("Using placeholder agent implementations")

        if init_status.get("analytics", False):
            available_analytics = [lib for lib, status in ANALYTICS_LIBRARIES.items() if status]
            health_status["available_features"].append(f"Analytics ({', '.join(available_analytics)})")

        return JSONResponse(
            status_code=200 if health_status["status"] == "healthy" else 206,
            content=health_status
        )

    except Exception as e:
        return JSONResponse(
            status_code=503,
            content={
                "status": "error",
                "timestamp": datetime.now().isoformat(),
                "error": str(e),
                "message": "Health check failed"
            }
        )

@app.post("/automate")
async def create_automation_task(
    background_tasks: BackgroundTasks,
    instruction: str = Form(..., description="Automation instruction"),
    platform: str = Form("auto-detect", description="Target platform"),
    files: List[UploadFile] = File(None, description="PDF files"),
    additional_screenshots: List[UploadFile] = File(None, description="Screenshot files")
):
    """Enhanced automation endpoint with comprehensive error handling"""
    try:
        logger.info(f"📥 New automation request: {instruction[:100]}...")

        # Validate files
        max_file_size = settings.files.get_upload_max_size_bytes()
        allowed_extensions = settings.files.allowed_extensions_list
        processed_files = []
        processed_screenshots = []

        # Process uploaded files
        if files:
            for file in files:
                if file.size > max_file_size:
                    raise HTTPException(
                        status_code=413,
                        detail=f"File {file.filename} too large. Maximum size: {settings.files.upload_max_file_size}"
                    )
                
                file_ext = file.filename.split('.')[-1].lower()
                if file_ext not in allowed_extensions:
                    raise HTTPException(
                        status_code=415,
                        detail=f"File type .{file_ext} not allowed. Allowed: {', '.join(allowed_extensions)}"
                    )
                
                content = await file.read()
                processed_files.append({
                    "filename": file.filename,
                    "content": content,
                    "size": len(content)
                })

        # Process screenshots
        if additional_screenshots:
            for screenshot in additional_screenshots:
                if screenshot.size <= max_file_size:
                    content = await screenshot.read()
                    processed_screenshots.append({
                        "filename": screenshot.filename,
                        "content": content,
                        "size": len(content)
                    })

        # Generate task ID
        if _task_generator:
            try:
                task_data = await _task_generator.create_new_task(
                    instruction=instruction,
                    platform=platform,
                    pdf_content=processed_files[0]["content"] if processed_files else None,
                    screenshots=[s["content"] for s in processed_screenshots],
                    additional_metadata={
                        "total_files": len(processed_files),
                        "total_screenshots": len(processed_screenshots),
                        "request_timestamp": datetime.now().isoformat()
                    }
                )
                task_id = task_data["task_id"]
                seq_no = task_data["seq_no"]
            except Exception as e:
                logger.error(f"❌ Task creation failed: {str(e)}")
                task_id = abs(hash(str(uuid.uuid4())))
                seq_no = len(task_status_store) + 1
        else:
            task_id = abs(hash(str(uuid.uuid4())))
            seq_no = len(task_status_store) + 1

        # Initialize task status
        initial_status = {
            "task_id": task_id,
            "seq_no": seq_no,
            "instruction": instruction,
            "platform": platform,
            "status": "queued",
            "current_agent": "supervisor",
            "progress": 0,
            "created_at": datetime.now().isoformat(),
            "started_at": None,
            "completed_at": None,
            "files_processed": len(processed_files),
            "screenshots_processed": len(processed_screenshots),
            "output_directory": f"./generated_code/{seq_no}",
            "agents_completed": [],
            "current_step": "initialization",
            "workflow_available": bool(_workflow),
            "database_available": bool(_database_manager),
            "analytics_available": ANALYTICS_AVAILABLE,
            "analytics_libraries": ANALYTICS_LIBRARIES.copy()
        }

        task_status_store[str(seq_no)] = initial_status

        # Setup output directory
        try:
            output_manager = OutputStructureManager(seq_no)
            directories = output_manager.create_complete_structure()
            initial_status["output_directories_created"] = len(directories)
        except Exception as e:
            logger.warning(f"⚠️ Output directory creation failed: {str(e)}")
            initial_status["output_directories_created"] = 0

        # Start workflow in background
        if _workflow and WORKFLOW_AVAILABLE:
            background_tasks.add_task(
                execute_workflow_background,
                task_id, seq_no, instruction, platform,
                processed_files, processed_screenshots
            )
            initial_status["execution_method"] = "langgraph_workflow"
        else:
            background_tasks.add_task(
                execute_fallback_workflow,
                task_id, seq_no, instruction, platform,
                processed_files, processed_screenshots
            )
            initial_status["execution_method"] = "fallback_simulation"

        logger.info(f"✅ Task {seq_no} queued successfully")

        return {
            "message": "Automation task created successfully",
            "task_id": task_id,
            "seq_no": seq_no,
            "status": "queued",
            "estimated_duration": "2-5 minutes",
            "status_url": f"/task/{seq_no}/status",
            "output_directory": f"./generated_code/{seq_no}",
            "execution_method": initial_status["execution_method"],
            "analytics_available": ANALYTICS_AVAILABLE,
            "analytics_libraries": ANALYTICS_LIBRARIES
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Automation request failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

async def execute_workflow_background(
    task_id: int, seq_no: int, instruction: str, platform: str,
    files: List[Dict], screenshots: List[Dict]
):
    """
    CRITICAL FIX: Proper async/sync hybrid execution for LangGraph workflow
    
    This fixes the core issue by:
    1. Creating state as a regular dict (not TypedDict) 
    2. Using hybrid async/sync execution strategy
    3. Proper error handling for both sync and async contexts
    """
    try:
        logger.info(f"🔄 Starting LangGraph workflow for task {seq_no}")

        # Update status
        if str(seq_no) in task_status_store:
            task_status_store[str(seq_no)].update({
                "status": "running",
                "started_at": datetime.now().isoformat(),
                "current_step": "agent1_blueprint"
            })

        # CRITICAL FIX: Create state as regular dict (not TypedDict)
        # This prevents the "'dict' object has no attribute 'task_id'" error
        state_dict = {
            "task_id": task_id,
            "seq_no": seq_no,
            "thread_id": f"task_{task_id}_{seq_no}",
            "checkpoint_reference": f"checkpoint_{seq_no}_{uuid.uuid4().hex[:8]}",
            "instruction": instruction,
            "platform": platform,
            "pdf_content": files[0]["content"] if files else None,
            "screenshots": [s["content"] for s in screenshots] if screenshots else [],
            "workflow_status": "initiated",
            "current_agent": "supervisor",
            "retry_count": 0,
            "max_retries": 3,
            "created_at": datetime.now().isoformat(),
            "started_at": None,
            "completed_at": None,
            "blueprint": None,
            "generated_code": None,
            "test_results": None,
            "final_reports": None,
            "agent_reviews": {},
            "collaboration_history": [],
            "supervisor_review": None,
            "execution_metadata": {}
        }

        # CRITICAL FIX: RunnableConfig for checkpointer
        config = {
            "configurable": {
                "thread_id": f"task_{seq_no}_{task_id}",
                "checkpoint_ns": f"aisa_task_{seq_no}",
            },
            "run_name": f"AISA_Task_{seq_no}",
            "tags": [f"task_{seq_no}", platform, "aisa_automation"]
        }

        # CRITICAL FIX: Hybrid async/sync execution strategy
        try:
            # Try async first (preferred for async nodes)
            logger.info("🔧 Attempting async execution (ainvoke)")
            result = await _workflow.ainvoke(state_dict, config=config)
            logger.info("✅ Async execution successful!")

        except Exception as async_error:
            # Check for specific SQLite sync error
            if "does not support async methods" in str(async_error):
                logger.info("⚠️ SqliteSaver requires sync execution - using anyio thread")
                
                # Fallback to sync execution in thread
                result = await anyio.to_thread.run_sync(
                    lambda: _workflow.invoke(state_dict, config=config)
                )
                logger.info("✅ Sync execution in thread successful!")
            else:
                # Re-raise other errors
                logger.error(f"❌ Workflow execution failed: {str(async_error)}")
                raise async_error

        # Update final status
        if str(seq_no) in task_status_store:
            task_status_store[str(seq_no)].update({
                "status": "completed",
                "completed_at": datetime.now().isoformat(),
                "progress": 100,
                "current_step": "completed",
                "workflow_result": {
                    "final_status": result.get("workflow_status", "completed"),
                    "agents_completed": list(result.get("agent_reviews", {}).keys()),
                    "overall_confidence": 0.85  # Default confidence
                }
            })

        logger.info(f"✅ LangGraph workflow completed for task {seq_no}")

    except Exception as e:
        logger.error(f"❌ LangGraph workflow failed for task {seq_no}: {str(e)}")
        if str(seq_no) in task_status_store:
            task_status_store[str(seq_no)].update({
                "status": "failed",
                "completed_at": datetime.now().isoformat(),
                "error": str(e),
                "current_step": "error"
            })

async def execute_fallback_workflow(
    task_id: int, seq_no: int, instruction: str, platform: str,
    files: List[Dict], screenshots: List[Dict]
):
    """Fallback workflow when LangGraph not available"""
    try:
        logger.info(f"🔄 Starting fallback workflow simulation for task {seq_no}")

        simulation_steps = [
            ("agent1_blueprint", "Analyzing documents and generating blueprint", 3),
            ("agent2_code_generation", "Generating automation scripts", 4),
            ("agent3_testing", "Testing and validation", 5),
            ("agent4_reporting", "Generating reports", 2)
        ]

        total_steps = sum(duration for _, _, duration in simulation_steps)
        current_progress = 0

        for step_name, step_description, duration in simulation_steps:
            if str(seq_no) in task_status_store:
                task_status_store[str(seq_no)].update({
                    "status": "running",
                    "current_step": step_name,
                    "current_description": step_description,
                    "progress": int((current_progress / total_steps) * 100)
                })

            await asyncio.sleep(duration)
            current_progress += duration

            # Create output files
            try:
                output_manager = OutputStructureManager(seq_no)
                if step_name == "agent2_code_generation":
                    script_content = f"""# Generated Automation Script
# Task: {instruction}
# Platform: {platform}
# Generated at: {datetime.now().isoformat()}

from playwright.sync_api import Playwright, sync_playwright

def run_automation(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    
    # Automation steps for: {instruction}
    
    print("Automation completed")
    context.close()
    browser.close()

if __name__ == "__main__":
    with sync_playwright() as playwright:
        run_automation(playwright)
"""
                    agent2_dir = output_manager.get_agent_directory(2)
                    with open(agent2_dir / "automation_script.py", "w") as f:
                        f.write(script_content)
                    
                    with open(agent2_dir / "requirements.txt", "w") as f:
                        f.write("playwright>=1.40.0\\nrequests>=2.31.0\\n")

            except Exception as e:
                logger.warning(f"⚠️ Failed to create output files: {str(e)}")

        # Final completion
        if str(seq_no) in task_status_store:
            task_status_store[str(seq_no)].update({
                "status": "completed",
                "completed_at": datetime.now().isoformat(),
                "progress": 100,
                "current_step": "completed",
                "simulation_result": {
                    "message": "Fallback workflow completed",
                    "generated_files": ["automation_script.py", "requirements.txt"],
                    "note": "This is a demonstration. Real automation requires full implementation.",
                    "analytics_note": f"Analytics {'available' if ANALYTICS_AVAILABLE else 'limited'}"
                }
            })

        logger.info(f"✅ Fallback workflow completed for task {seq_no}")

    except Exception as e:
        logger.error(f"❌ Fallback workflow failed for task {seq_no}: {str(e)}")
        if str(seq_no) in task_status_store:
            task_status_store[str(seq_no)].update({
                "status": "failed",
                "completed_at": datetime.now().isoformat(),
                "error": str(e)
            })

@app.get("/task/{seq_no}/status")
async def get_task_status(seq_no: int):
    """Get detailed task status"""
    try:
        seq_no_str = str(seq_no)
        if seq_no_str not in task_status_store:
            raise HTTPException(status_code=404, detail=f"Task {seq_no} not found")

        status = task_status_store[seq_no_str].copy()
        status["server_time"] = datetime.now().isoformat()
        
        # Calculate duration
        if status.get("started_at"):
            from datetime import datetime
            started = datetime.fromisoformat(status["started_at"])
            if status.get("completed_at"):
                completed = datetime.fromisoformat(status["completed_at"])
                status["duration_seconds"] = (completed - started).total_seconds()
            else:
                status["duration_seconds"] = (datetime.now() - started).total_seconds()

        # Check for output files
        output_dir = Path(f"./generated_code/{seq_no}")
        if output_dir.exists():
            status["output_files"] = []
            for agent_dir in output_dir.iterdir():
                if agent_dir.is_dir():
                    files = [f.name for f in agent_dir.iterdir() if f.is_file()]
                    if files:
                        status["output_files"].append({
                            "agent": agent_dir.name,
                            "files": files
                        })

        return status

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get task status: {str(e)}")

@app.get("/task/{seq_no}/files/{agent}/{filename}")
async def download_task_file(seq_no: int, agent: str, filename: str):
    """Download specific task output file"""
    try:
        file_path = Path(f"./generated_code/{seq_no}/{agent}/{filename}")
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        return FileResponse(
            path=str(file_path),
            filename=filename,
            media_type='application/octet-stream'
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to download file: {str(e)}")

@app.get("/tasks")
async def list_all_tasks(limit: int = 50):
    """List all automation tasks"""
    try:
        tasks = []
        for seq_no_str, status in list(task_status_store.items())[-limit:]:
            task_summary = {
                "seq_no": status["seq_no"],
                "task_id": status["task_id"],
                "instruction": status["instruction"][:100] + "..." if len(status["instruction"]) > 100 else status["instruction"],
                "platform": status["platform"],
                "status": status["status"],
                "created_at": status["created_at"],
                "progress": status.get("progress", 0)
            }
            tasks.append(task_summary)

        return {
            "tasks": tasks,
            "total_tasks": len(task_status_store),
            "showing": len(tasks)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list tasks: {str(e)}")

# Run server directly when script is executed
if __name__ == "__main__":
    host = getattr(settings.api, 'api_host', '0.0.0.0')
    port = getattr(settings.api, 'api_port', 8000)
    
    print(f"🚀 Starting AISA Framework on http://{host}:{port}")
    print(f"📖 API Documentation: http://{host}:{port}/docs")
    print(f"🔍 Health Check: http://{host}:{port}/health")
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=True,
        access_log=True
    )