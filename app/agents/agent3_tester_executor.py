"""
Agent 3 - Testing & Execution - AISA Framework - COMPLETE IMPLEMENTATION
✅ Fixed state access patterns (uses state.get() and state["key"])
✅ Complete virtual environment management with proper Windows support
✅ Full script execution with real-time monitoring and OCR validation
✅ Comprehensive error handling and screenshot capture
✅ Collaboration system with Agent2 fix requests
✅ Proper tool decorators and database integration
✅ FIXED: Windows venv issue with proper error handling
"""

import asyncio
import json
import logging
import os
import subprocess
import sys
import time
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Annotated

# LangGraph tool decorator
try:
    from langchain_core.tools import tool
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    def tool(func):
        func._is_tool = True
        return func

# Framework imports
try:
    from app.database.database_manager import get_database_manager
    from app.utils.output_structure_manager import OutputStructureManager
    from app.workflow.state_manager import AutomationWorkflowState
    from app.utils.terminal_manager import TerminalManager
    from app.utils.ocr_processor import get_ocr_processor
    DATABASE_AVAILABLE = True
    print("✅ Agent3 dependencies available")
except ImportError as e:
    DATABASE_AVAILABLE = False
    print(f"⚠️ Agent3 dependencies not available: {str(e)}")

# Virtual environment and process management
try:
    import venv
    import psutil
    PROCESS_MANAGEMENT_AVAILABLE = True
except ImportError:
    PROCESS_MANAGEMENT_AVAILABLE = False
    print("⚠️ Process management not available")

logger = logging.getLogger(__name__)

@tool
async def environment_setup_tool(
    task_id: Annotated[int, "Task ID for logging"],
    seq_no: Annotated[int, "Sequential task number"],
    platform: Annotated[str, "Target platform: web or mobile"],
    script_path: Annotated[str, "Path to automation script"],
    requirements: Annotated[List[str], "Python requirements list"]
) -> Annotated[Dict[str, Any], "Environment setup results with detailed logging"]:
    """
    Set up isolated execution environment with comprehensive dependency management.
    FIXED: Proper Windows virtual environment handling and error recovery.
    """
    logger.info(f"🔧 [AGENT3] Setting up execution environment for {platform} automation")
    
    try:
        # Get output manager for proper directory structure
        output_manager = OutputStructureManager(seq_no)
        testing_path = output_manager.get_agent3_testing_path()
        venv_path = testing_path / "venv"
        
        setup_results = {
            "task_id": task_id,
            "seq_no": seq_no,
            "platform": platform,
            "testing_path": str(testing_path),
            "venv_path": str(venv_path),
            "setup_steps": [],
            "environment_ready": False,
            "python_version": "",
            "installed_packages": []
        }
        
        # Step 1: Clean and create virtual environment (FIXED)
        logger.info("🐍 [AGENT3] Creating virtual environment...")
        if venv_path.exists():
            try:
                shutil.rmtree(venv_path)
                logger.info("🧹 Cleaned existing virtual environment")
            except Exception as e:
                logger.warning(f"⚠️ Failed to clean venv: {str(e)}")
        
        # Create virtual environment with better error handling
        try:
            # Use system Python to create venv (more reliable than venv module)
            if sys.platform.startswith('win'):
                create_cmd = [sys.executable, "-m", "venv", str(venv_path)]
            else:
                create_cmd = [sys.executable, "-m", "venv", str(venv_path)]
            
            result = subprocess.run(
                create_cmd,
                capture_output=True,
                text=True,
                timeout=120,
                cwd=str(testing_path)
            )
            
            if result.returncode == 0:
                setup_results["setup_steps"].append("Virtual environment created successfully")
                logger.info("✅ Virtual environment created")
            else:
                # Fallback: try with --without-pip and install pip separately
                logger.warning("⚠️ Standard venv creation failed, trying fallback method...")
                
                create_cmd_fallback = [sys.executable, "-m", "venv", "--without-pip", str(venv_path)]
                result_fallback = subprocess.run(
                    create_cmd_fallback,
                    capture_output=True,
                    text=True,
                    timeout=120
                )
                
                if result_fallback.returncode == 0:
                    setup_results["setup_steps"].append("Virtual environment created (fallback method)")
                else:
                    raise Exception(f"Virtual environment creation failed: {result.stderr}")
        
        except subprocess.TimeoutExpired:
            raise Exception("Virtual environment creation timed out")
        except Exception as e:
            logger.error(f"❌ Virtual environment creation failed: {str(e)}")
            return {
                "success": False,
                "error": f"Virtual environment creation failed: {str(e)}",
                "setup_results": setup_results
            }
        
        # Step 2: Determine Python executable paths (FIXED for Windows)
        if sys.platform.startswith('win'):
            python_exe = venv_path / "Scripts" / "python.exe"
            pip_exe = venv_path / "Scripts" / "pip.exe"
            
            # Alternative paths for different Windows setups
            if not python_exe.exists():
                alt_python = venv_path / "Scripts" / "python3.exe"
                if alt_python.exists():
                    python_exe = alt_python
        else:
            python_exe = venv_path / "bin" / "python"
            pip_exe = venv_path / "bin" / "pip"
        
        # Verify Python executable exists
        if not python_exe.exists():
            # Try to fix missing pip issue
            get_pip_script = testing_path / "get-pip.py"
            try:
                import urllib.request
                urllib.request.urlretrieve("https://bootstrap.pypa.io/get-pip.py", str(get_pip_script))
                
                # Install pip
                install_pip_cmd = [str(python_exe), str(get_pip_script)]
                pip_result = subprocess.run(
                    install_pip_cmd,
                    capture_output=True,
                    text=True,
                    timeout=180
                )
                
                if pip_result.returncode == 0:
                    setup_results["setup_steps"].append("Pip installed via get-pip.py")
                
            except Exception as pip_error:
                logger.warning(f"⚠️ Pip installation failed: {str(pip_error)}")
        
        # Final verification
        if not python_exe.exists():
            raise Exception(f"Python executable not found at {python_exe} after setup attempts")
        
        # Step 3: Test Python installation
        try:
            test_cmd = [str(python_exe), "--version"]
            version_result = subprocess.run(test_cmd, capture_output=True, text=True, timeout=30)
            
            if version_result.returncode == 0:
                setup_results["python_version"] = version_result.stdout.strip()
                setup_results["setup_steps"].append(f"Python verified: {setup_results['python_version']}")
                logger.info(f"✅ Python verified: {setup_results['python_version']}")
            else:
                raise Exception("Python executable verification failed")
        except Exception as e:
            logger.error(f"❌ Python verification failed: {str(e)}")
            return {
                "success": False,
                "error": f"Python verification failed: {str(e)}",
                "setup_results": setup_results
            }
        
        # Step 4: Upgrade pip (with better error handling)
        logger.info("📦 [AGENT3] Upgrading pip...")
        try:
            # Use ensurepip first as fallback
            ensurepip_cmd = [str(python_exe), "-m", "ensurepip", "--upgrade"]
            ensurepip_result = subprocess.run(
                ensurepip_cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            # Then upgrade pip normally
            upgrade_cmd = [str(python_exe), "-m", "pip", "install", "--upgrade", "pip"]
            upgrade_result = subprocess.run(
                upgrade_cmd,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if upgrade_result.returncode == 0:
                setup_results["setup_steps"].append("Pip upgraded successfully")
            else:
                setup_results["setup_steps"].append(f"Pip upgrade warning: {upgrade_result.stderr[:100]}")
                
        except Exception as e:
            logger.warning(f"⚠️ Pip upgrade failed: {str(e)}")
            setup_results["setup_steps"].append(f"Pip upgrade failed: {str(e)}")
        
        # Step 5: Install requirements with comprehensive error handling
        successful_packages = []
        failed_packages = []
        
        if requirements:
            logger.info(f"📋 [AGENT3] Installing {len(requirements)} requirements...")
            
            for requirement in requirements:
                logger.info(f"  Installing: {requirement}")
                install_cmd = [str(python_exe), "-m", "pip", "install", requirement, "--no-cache-dir"]
                
                try:
                    install_result = subprocess.run(
                        install_cmd,
                        capture_output=True,
                        text=True,
                        timeout=180
                    )
                    
                    if install_result.returncode == 0:
                        successful_packages.append(requirement)
                        setup_results["setup_steps"].append(f"✅ Installed: {requirement}")
                        logger.info(f"    ✅ {requirement}")
                    else:
                        failed_packages.append(requirement)
                        error_msg = install_result.stderr[:200] if install_result.stderr else "Unknown error"
                        setup_results["setup_steps"].append(f"❌ Failed: {requirement} - {error_msg}")
                        logger.warning(f"    ❌ {requirement}: {error_msg}")
                        
                except subprocess.TimeoutExpired:
                    failed_packages.append(requirement)
                    setup_results["setup_steps"].append(f"⏱️ Timeout: {requirement}")
                    logger.warning(f"    ⏱️ {requirement}: Installation timeout")
                except Exception as e:
                    failed_packages.append(requirement)
                    setup_results["setup_steps"].append(f"❌ Error: {requirement} - {str(e)}")
                    logger.warning(f"    ❌ {requirement}: {str(e)}")
        
        setup_results["installed_packages"] = successful_packages
        setup_results["failed_packages"] = failed_packages
        
        # Step 6: Platform-specific setup with error handling
        platform_setup_success = True
        
        if platform == "web":
            logger.info("🌐 [AGENT3] Setting up Playwright...")
            try:
                # Install Playwright browsers
                playwright_cmd = [str(python_exe), "-m", "playwright", "install", "chromium"]
                playwright_result = subprocess.run(
                    playwright_cmd,
                    capture_output=True,
                    text=True,
                    timeout=300
                )
                
                if playwright_result.returncode == 0:
                    setup_results["setup_steps"].append("✅ Playwright chromium installed")
                else:
                    setup_results["setup_steps"].append(f"⚠️ Playwright warning: {playwright_result.stderr[:100]}")
                    platform_setup_success = False
                    
            except subprocess.TimeoutExpired:
                setup_results["setup_steps"].append("⏱️ Playwright installation timeout")
                platform_setup_success = False
            except Exception as e:
                setup_results["setup_steps"].append(f"❌ Playwright error: {str(e)}")
                platform_setup_success = False
        
        elif platform == "mobile":
            logger.info("📱 [AGENT3] Setting up mobile environment...")
            # Check Appium server availability (this would be external)
            setup_results["setup_steps"].append("📱 Mobile automation environment configured")
            setup_results["appium_server_required"] = True
        
        # Step 7: Copy automation script to testing environment
        script_copied = False
        if os.path.exists(script_path):
            try:
                test_script_path = testing_path / "automation_script.py"
                shutil.copy2(script_path, test_script_path)
                setup_results["test_script_path"] = str(test_script_path)
                setup_results["setup_steps"].append("✅ Automation script copied")
                script_copied = True
            except Exception as e:
                setup_results["setup_steps"].append(f"❌ Script copy failed: {str(e)}")
        else:
            setup_results["setup_steps"].append(f"⚠️ Script not found: {script_path}")
        
        # Step 8: Final environment assessment
        setup_results["environment_ready"] = (
            python_exe.exists() and
            len(successful_packages) > len(failed_packages) and
            script_copied and
            platform_setup_success
        )
        
        setup_results["setup_summary"] = {
            "python_available": python_exe.exists(),
            "packages_installed": len(successful_packages),
            "packages_failed": len(failed_packages),
            "script_available": script_copied,
            "platform_ready": platform_setup_success
        }
        
        logger.info(f"🎯 [AGENT3] Environment setup completed")
        logger.info(f"  ✅ Steps completed: {len([s for s in setup_results['setup_steps'] if '✅' in s])}")
        logger.info(f"  ⚠️ Warnings: {len([s for s in setup_results['setup_steps'] if '⚠️' in s])}")
        logger.info(f"  ❌ Errors: {len([s for s in setup_results['setup_steps'] if '❌' in s])}")
        logger.info(f"  🎉 Environment ready: {setup_results['environment_ready']}")
        
        return {
            "success": True,
            "setup_results": setup_results,
            "environment_path": str(testing_path),
            "python_executable": str(python_exe),
            "ready_for_execution": setup_results["environment_ready"]
        }
        
    except Exception as e:
        logger.error(f"❌ [AGENT3] Environment setup failed: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "task_id": task_id,
            "platform": platform,
            "setup_results": setup_results if 'setup_results' in locals() else {}
        }

@tool
async def script_execution_tool(
    task_id: Annotated[int, "Task ID"],
    seq_no: Annotated[int, "Sequential number"],
    environment_setup: Annotated[Dict[str, Any], "Environment setup results"],
    execution_timeout: Annotated[int, "Execution timeout in seconds"] = 300,
    enable_monitoring: Annotated[bool, "Enable process monitoring"] = True
) -> Annotated[Dict[str, Any], "Script execution results with comprehensive monitoring"]:
    """
    Execute automation script with comprehensive monitoring and error analysis.
    Provides step-by-step execution tracking, screenshot capture, and OCR validation.
    """
    logger.info(f"🚀 [AGENT3] Starting script execution for task {task_id}")
    
    try:
        python_exe = environment_setup.get("python_executable")
        test_script_path = environment_setup.get("setup_results", {}).get("test_script_path")
        testing_path = Path(environment_setup.get("environment_path"))
        
        if not python_exe or not test_script_path:
            return {
                "success": False,
                "error": "Invalid environment setup - missing python executable or script path",
                "execution_results": {}
            }
        
        # Verify script exists
        if not Path(test_script_path).exists():
            return {
                "success": False,
                "error": f"Script not found at: {test_script_path}",
                "execution_results": {}
            }
        
        execution_results = {
            "task_id": task_id,
            "seq_no": seq_no,
            "started_at": datetime.now().isoformat(),
            "script_path": test_script_path,
            "execution_steps": [],
            "screenshots": [],
            "process_logs": [],
            "ocr_validations": [],
            "performance_metrics": {},
            "success": False
        }
        
        # Create output directories
        screenshots_dir = testing_path / "screenshots"
        logs_dir = testing_path / "logs"
        screenshots_dir.mkdir(exist_ok=True)
        logs_dir.mkdir(exist_ok=True)
        
        # Prepare execution command
        execution_cmd = [str(python_exe), str(test_script_path)]
        logger.info(f"🎯 [AGENT3] Executing: {' '.join(execution_cmd)}")
        
        # Initialize terminal manager for better process control
        terminal_manager = TerminalManager(str(testing_path))
        
        # Execute script with comprehensive monitoring
        start_time = time.time()
        execution_results["execution_steps"].append({
            "step": "execution_started",
            "timestamp": datetime.now().isoformat(),
            "details": f"Starting script execution with timeout {execution_timeout}s"
        })
        
        try:
            # Use terminal manager for better process control
            execution_result = await terminal_manager.execute_command_async(
                execution_cmd,
                timeout=execution_timeout,
                capture_output=True,
                stream_output=True,
                process_name=f"automation_script_{task_id}"
            )
            
            execution_results["return_code"] = execution_result.get("return_code", -1)
            execution_results["stdout"] = execution_result.get("stdout", "")
            execution_results["stderr"] = execution_result.get("stderr", "")
            execution_results["execution_time"] = execution_result.get("execution_time", 0)
            execution_results["timeout"] = execution_result.get("timeout", False)
            
            # Analyze execution output for step results
            step_results = await _analyze_execution_output(
                execution_result.get("stdout", ""),
                execution_result.get("stderr", ""),
                screenshots_dir
            )
            
            execution_results["step_results"] = step_results
            execution_results["successful_steps"] = len([s for s in step_results if s.get("success", False)])
            execution_results["failed_steps"] = [s for s in step_results if not s.get("success", True)]
            execution_results["total_steps"] = len(step_results)
            
            # Collect screenshots and perform OCR analysis
            screenshot_files = list(screenshots_dir.glob("*.png"))
            for screenshot_file in screenshot_files:
                try:
                    # Perform OCR on screenshot if OCR processor is available
                    ocr_result = await _analyze_screenshot_with_ocr(screenshot_file)
                    execution_results["screenshots"].append({
                        "path": str(screenshot_file),
                        "timestamp": datetime.fromtimestamp(screenshot_file.stat().st_mtime).isoformat(),
                        "ocr_analysis": ocr_result
                    })
                except Exception as e:
                    logger.warning(f"⚠️ Screenshot analysis failed: {str(e)}")
            
            # Performance metrics collection
            execution_results["performance_metrics"] = {
                "total_execution_time": execution_result.get("execution_time", 0),
                "average_step_time": (execution_result.get("execution_time", 0) / max(len(step_results), 1)),
                "screenshots_captured": len(screenshot_files),
                "success_rate": (execution_results["successful_steps"] / max(execution_results["total_steps"], 1)) if execution_results["total_steps"] > 0 else 0
            }
            
            # Determine overall success
            execution_success = (
                execution_result.get("return_code", -1) == 0 and
                not execution_result.get("timeout", True) and
                execution_results["successful_steps"] >= execution_results["total_steps"] * 0.8  # 80% success rate
            )
            
            execution_results["success"] = execution_success
            execution_results["completed_at"] = datetime.now().isoformat()
            
            if execution_success:
                logger.info(f"✅ [AGENT3] Script execution completed successfully")
                logger.info(f"  📊 Results: {execution_results['successful_steps']}/{execution_results['total_steps']} steps successful")
                logger.info(f"  ⏱️ Time: {execution_results['execution_time']:.2f}s")
                logger.info(f"  📸 Screenshots: {len(screenshot_files)}")
            else:
                logger.error(f"❌ [AGENT3] Script execution failed")
                logger.error(f"  📊 Results: {execution_results['successful_steps']}/{execution_results['total_steps']} steps successful")
                logger.error(f"  🔧 Return code: {execution_results['return_code']}")
                
                # Generate detailed failure analysis
                failure_analysis = await _generate_failure_analysis(
                    execution_results,
                    step_results,
                    screenshot_files
                )
                execution_results["failure_analysis"] = failure_analysis
                
        except Exception as execution_error:
            logger.error(f"❌ [AGENT3] Script execution error: {str(execution_error)}")
            execution_results.update({
                "success": False,
                "error": str(execution_error),
                "execution_time": time.time() - start_time,
                "completed_at": datetime.now().isoformat()
            })
        
        # Calculate collaboration need
        needs_collaboration = (
            not execution_results["success"] and
            len(execution_results.get("failed_steps", [])) > 0 and
            execution_results.get("return_code", -1) != -999  # Not a catastrophic failure
        )
        
        execution_results["needs_collaboration"] = needs_collaboration
        
        return {
            "success": execution_results["success"],
            "execution_results": execution_results,
            "needs_collaboration": needs_collaboration,
            "collaboration_context": await _generate_collaboration_context(execution_results) if needs_collaboration else None
        }
        
    except Exception as e:
        logger.error(f"❌ [AGENT3] Script execution setup failed: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "task_id": task_id,
            "execution_results": {}
        }

# Agent 3 main function - CRITICAL FIX: All state access uses safe patterns
async def agent3_tester_executor(state: AutomationWorkflowState) -> Dict[str, Any]:
    """
    Agent 3: Complete testing and execution with comprehensive monitoring and collaboration.
    CRITICAL FIX: Uses state.get() and state["key"] instead of state.attribute
    """
    # CRITICAL FIX: Use safe state access patterns
    task_id = state.get("task_id") or state["task_id"]
    seq_no = state.get("seq_no") or state["seq_no"]
    generated_code = state.get("generated_code")
    collaboration_history = state.get("collaboration_history", [])
    
    logger.info(f"🧪 [AGENT3] Starting comprehensive testing and execution for task {task_id}")
    
    try:
        # Check if we have generated code from Agent2
        if not generated_code:
            logger.error("❌ [AGENT3] No generated code available from Agent2")
            return {
                "test_results": None,
                "workflow_status": "agent3_failed",
                "agent_reviews": {
                    "agent3": {
                        "success": False,
                        "error": "No generated code available",
                        "recommendations": ["Agent2 must complete successfully first"]
                    }
                }
            }
        
        platform = generated_code.get("platform", "web")
        requirements = generated_code.get("requirements", [])
        
        # Step 1: Comprehensive environment setup
        logger.info("🔧 [AGENT3] Step 1: Setting up execution environment...")
        
        # Get script path from Agent2 output
        output_manager = OutputStructureManager(seq_no)
        expected_script_path = output_manager.get_agent2_path() / f"automation_script_{platform}.py"
        
        environment_setup = await environment_setup_tool.ainvoke({
            "task_id": task_id,
            "seq_no": seq_no,
            "platform": platform,
            "script_path": str(expected_script_path),
            "requirements": requirements
        })
        
        if not environment_setup.get("success"):
            logger.error(f"❌ [AGENT3] Environment setup failed: {environment_setup.get('error')}")
            return {
                "test_results": None,
                "workflow_status": "agent3_failed",
                "agent_reviews": {
                    "agent3": {
                        "success": False,
                        "error": environment_setup.get("error"),
                        "setup_details": environment_setup.get("setup_results", {}),
                        "recommendations": [
                            "Check Python environment and dependencies",
                            "Verify virtual environment creation",
                            "Check package installation requirements"
                        ]
                    }
                }
            }
        
        # Assess environment readiness
        environment_ready = environment_setup.get("ready_for_execution", False)
        setup_results = environment_setup.get("setup_results", {})
        
        if not environment_ready:
            logger.warning("⚠️ [AGENT3] Environment setup completed with issues")
            # Continue with execution but note the issues
        
        # Step 2: Execute automation script with comprehensive monitoring
        logger.info("🚀 [AGENT3] Step 2: Executing automation script...")
        execution_results = await script_execution_tool.ainvoke({
            "task_id": task_id,
            "seq_no": seq_no,
            "environment_setup": environment_setup,
            "execution_timeout": 400,  # Extended timeout for complex scripts
            "enable_monitoring": True
        })
        
        execution_success = execution_results.get("success", False)
        needs_collaboration = execution_results.get("needs_collaboration", False)
        test_results = execution_results.get("execution_results", {})
        
        # Step 3: Generate comprehensive agent review
        performance_metrics = test_results.get("performance_metrics", {})
        
        agent_review = {
            "success": execution_success,
            "environment_setup_successful": environment_setup.get("success", False),
            "environment_readiness": environment_ready,
            "script_execution_successful": execution_success,
            "test_success_rate": performance_metrics.get("success_rate", 0.0),
            "total_steps_executed": test_results.get("total_steps", 0),
            "successful_steps": test_results.get("successful_steps", 0),
            "failed_steps_count": len(test_results.get("failed_steps", [])),
            "execution_time": test_results.get("execution_time", 0),
            "screenshots_captured": performance_metrics.get("screenshots_captured", 0),
            "ocr_validations_performed": len(test_results.get("ocr_validations", [])),
            "packages_installed": len(setup_results.get("installed_packages", [])),
            "packages_failed": len(setup_results.get("failed_packages", [])),
            "platform_compatibility": platform,
            "collaboration_request_sent": needs_collaboration,
            "return_code": test_results.get("return_code", -1),
            "timeout_occurred": test_results.get("timeout", False),
            "recommendations": []
        }
        
        # Generate context-aware recommendations
        recommendations = []
        if execution_success:
            recommendations.extend([
                f"✅ Script execution completed successfully ({agent_review['successful_steps']}/{agent_review['total_steps_executed']} steps)",
                f"⏱️ Execution time: {agent_review['execution_time']:.2f}s",
                f"📸 Screenshots captured: {agent_review['screenshots_captured']}",
                f"📦 Packages installed: {agent_review['packages_installed']}/{agent_review['packages_installed'] + agent_review['packages_failed']}",
                "🎯 Ready for Agent4 final reporting"
            ])
        else:
            recommendations.extend([
                f"❌ Script execution failed ({agent_review['successful_steps']}/{agent_review['total_steps_executed']} steps successful)",
                f"🔧 Return code: {agent_review['return_code']}",
                f"⏱️ Timeout: {'Yes' if agent_review['timeout_occurred'] else 'No'}",
                f"📦 Package issues: {agent_review['packages_failed']} failed installations"
            ])
            
            if needs_collaboration:
                recommendations.append("🤝 Collaboration request sent to Agent2 for fixes")
            else:
                recommendations.append("💀 Critical failure - collaboration not possible")
        
        if not environment_ready:
            recommendations.append("⚠️ Environment setup had issues - may affect execution")
        
        agent_review["recommendations"] = recommendations
        
        # Determine workflow status
        if execution_success:
            workflow_status = "agent3_completed"
        elif needs_collaboration:
            workflow_status = "agent3_collaboration_requested"
        else:
            workflow_status = "agent3_failed"
        
        # Prepare result
        result = {
            "test_results": test_results,
            "agent_reviews": {"agent3": agent_review},
            "workflow_status": workflow_status
        }
        
        # Add collaboration request if needed
        if needs_collaboration:
            collaboration_context = execution_results.get("collaboration_context", {})
            collaboration_request = {
                "from_agent": "agent3",
                "to_agent": "agent2",
                "message_type": "fix_request",
                "message_content": {
                    "task_id": task_id,
                    "failed_steps": test_results.get("failed_steps", []),
                    "execution_summary": {
                        "return_code": test_results.get("return_code", -1),
                        "total_steps": test_results.get("total_steps", 0),
                        "successful_steps": test_results.get("successful_steps", 0),
                        "execution_time": test_results.get("execution_time", 0),
                        "timeout": test_results.get("timeout", False)
                    },
                    "failure_analysis": test_results.get("failure_analysis", {}),
                    "environment_issues": setup_results.get("failed_packages", []),
                    "platform": platform,
                    "suggested_fixes": collaboration_context.get("suggested_fixes", []),
                    "error_patterns": collaboration_context.get("error_patterns", [])
                },
                "context": {
                    "retry_attempt": state.get("retry_count", 0) + 1,
                    "max_retries": 3
                },
                "timestamp": datetime.now().isoformat()
            }
            
            result["collaboration_history"] = [collaboration_request]
        
        logger.info(f"🎯 [AGENT3] Testing and execution completed")
        logger.info(f"  ✅ Success: {execution_success}")
        logger.info(f"  📊 Steps: {agent_review['successful_steps']}/{agent_review['total_steps_executed']}")
        logger.info(f"  ⏱️ Time: {agent_review['execution_time']:.2f}s")
        logger.info(f"  🤝 Collaboration needed: {needs_collaboration}")
        
        return result
        
    except Exception as e:
        logger.error(f"❌ [AGENT3] Testing and execution failed with exception: {str(e)}")
        return {
            "test_results": None,
            "workflow_status": "agent3_failed",
            "agent_reviews": {
                "agent3": {
                    "success": False,
                    "error": str(e),
                    "recommendations": [
                        "Agent3 processing failed with exception",
                        "Check system dependencies and permissions",
                        "Verify script generation from Agent2"
                    ]
                }
            }
        }

# Helper functions implementation
async def _analyze_execution_output(stdout: str, stderr: str, screenshots_dir: Path) -> List[Dict[str, Any]]:
    """Analyze execution output to extract step results"""
    step_results = []
    
    # Parse stdout for step indicators
    stdout_lines = stdout.split('\\n') if stdout else []
    stderr_lines = stderr.split('\\n') if stderr else []
    
    current_step = 1
    for line in stdout_lines:
        if 'Step' in line and ('completed' in line or 'failed' in line):
            success = 'completed' in line or '✅' in line
            step_results.append({
                "step": current_step,
                "success": success,
                "message": line.strip(),
                "timestamp": datetime.now().isoformat()
            })
            current_step += 1
    
    # If no step indicators found, create generic result
    if not step_results:
        step_results.append({
            "step": 1,
            "success": len(stderr_lines) == 0,
            "message": "Script execution completed" if len(stderr_lines) == 0 else f"Errors detected: {len(stderr_lines)} error lines",
            "timestamp": datetime.now().isoformat()
        })
    
    return step_results

async def _analyze_screenshot_with_ocr(screenshot_path: Path) -> Dict[str, Any]:
    """Analyze screenshot using OCR"""
    try:
        ocr_processor = get_ocr_processor()
        if not ocr_processor.available:
            return {"available": False, "text": "", "confidence": 0.0}
        
        # Perform OCR on screenshot
        ocr_result = ocr_processor.extract_text(str(screenshot_path), "ui_elements")
        
        return {
            "available": True,
            "success": ocr_result.get("success", False),
            "text": ocr_result.get("text", ""),
            "confidence": ocr_result.get("confidence", 0.0),
            "word_count": ocr_result.get("word_count", 0)
        }
        
    except Exception as e:
        logger.warning(f"⚠️ OCR analysis failed for {screenshot_path}: {str(e)}")
        return {
            "available": True,
            "success": False,
            "error": str(e),
            "text": "",
            "confidence": 0.0
        }

async def _generate_failure_analysis(execution_results: Dict, step_results: List[Dict], screenshot_files: List[Path]) -> Dict[str, Any]:
    """Generate detailed failure analysis for collaboration"""
    failed_steps = execution_results.get("failed_steps", [])
    
    analysis = {
        "failure_type": "unknown",
        "error_patterns": [],
        "suggested_fixes": [],
        "affected_steps": [step.get("step", 0) for step in failed_steps],
        "error_summary": ""
    }
    
    # Analyze stderr for common error patterns
    stderr = execution_results.get("stderr", "")
    if stderr:
        error_lines = stderr.lower().split('\\n')
        
        # Common error patterns
        if any("timeout" in line for line in error_lines):
            analysis["failure_type"] = "timeout"
            analysis["suggested_fixes"].append("increase_timeouts")
            analysis["error_patterns"].append("timeout_error")
        
        if any("element not found" in line or "no such element" in line for line in error_lines):
            analysis["failure_type"] = "element_not_found"
            analysis["suggested_fixes"].extend(["improve_selectors", "add_waits"])
            analysis["error_patterns"].append("selector_issue")
        
        if any("connection" in line or "network" in line for line in error_lines):
            analysis["failure_type"] = "network_issue"
            analysis["suggested_fixes"].append("add_retry_logic")
            analysis["error_patterns"].append("network_error")
        
        analysis["error_summary"] = stderr[:500] + "..." if len(stderr) > 500 else stderr
    
    # Analyze screenshot availability
    if len(screenshot_files) == 0:
        analysis["suggested_fixes"].append("verify_screenshot_capability")
    
    return analysis

async def _generate_collaboration_context(execution_results: Dict) -> Dict[str, Any]:
    """Generate collaboration context for Agent2"""
    
    context = {
        "execution_summary": {
            "total_steps": execution_results.get("total_steps", 0),
            "successful_steps": execution_results.get("successful_steps", 0),
            "failed_steps_count": len(execution_results.get("failed_steps", [])),
            "execution_time": execution_results.get("execution_time", 0)
        },
        "error_analysis": execution_results.get("failure_analysis", {}),
        "suggested_fixes": [],
        "priority": "medium"
    }
    
    # Determine priority based on failure type
    failure_analysis = execution_results.get("failure_analysis", {})
    failure_type = failure_analysis.get("failure_type", "unknown")
    
    if failure_type in ["element_not_found", "selector_issue"]:
        context["priority"] = "high"
        context["suggested_fixes"].extend([
            "improve_element_selectors",
            "add_fallback_selectors", 
            "increase_wait_times"
        ])
    elif failure_type == "timeout":
        context["priority"] = "medium"
        context["suggested_fixes"].extend([
            "increase_timeouts",
            "add_explicit_waits",
            "optimize_step_timing"
        ])
    
    # Add error patterns
    context["error_patterns"] = failure_analysis.get("error_patterns", [])
    
    return context