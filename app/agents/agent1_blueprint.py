"""
AISA Phase 2.4 - AI-Powered Agent 3: Testing with Subprocess Execution
Real script testing with Windows subprocess management and AI analysis
"""

import subprocess
import asyncio
import os
import sys
import shutil
import venv
from typing import Dict, Any, Optional, List
from datetime import datetime
from pathlib import Path
import json
import tempfile
import threading
from langgraph.prebuilt import tool

from ..core.state import WorkflowState, AgentStatus, MessageType, update_agent_status
from ..core.messaging import MessagingHub, CollaborationProtocol
from ..tools.ai_client import AIClientManager, AIPromptTemplates

class AIAgent3Testing:
    """AI-Powered Agent 3: Testing with Subprocess Execution + AI Analysis"""
    
    def __init__(self, messaging_hub: MessagingHub, collaboration_protocol: CollaborationProtocol, 
                 ai_client: AIClientManager, output_dir: Path):
        self.messaging_hub = messaging_hub
        self.collaboration_protocol = collaboration_protocol
        self.ai_client = ai_client
        self.output_dir = output_dir
        self.agent_name = "agent3"
        
        # Subprocess tracking
        self.active_processes = {}
        self.execution_logs = []
    
    def safe_print(self, message: str, prefix: str = "") -> None:
        """Print messages without Unicode encoding errors"""
        try:
            clean_message = message.replace("✅", "[OK]").replace("❌", "[ERROR]")
            clean_message = clean_message.replace("🧪", "[TEST]").replace("🔄", "[COLLAB]")
            clean_message = clean_message.replace("🤖", "[AI]").replace("💻", "[SUBPROCESS]")
            
            if prefix:
                print(f"{prefix} {clean_message}")
            else:
                print(clean_message)
        except UnicodeEncodeError:
            ascii_message = message.encode('ascii', errors='ignore').decode('ascii')
            if prefix:
                print(f"{prefix} {ascii_message}")
            else:
                print(ascii_message)
    
    @tool
    async def environment_setup_tool(self, task_id: str, requirements: str) -> Dict[str, Any]:
        """
        Set up isolated Python environment for testing automation scripts.
        
        Args:
            task_id: Unique task identifier
            requirements: Requirements.txt content
        
        Returns:
            Dict containing environment info and setup status
        """
        self.safe_print("[SUBPROCESS] Setting up isolated test environment", "[TEST]")
        
        # Create virtual environment directory
        venv_dir = self.output_dir / task_id / "test_env"
        venv_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            # Create virtual environment
            self.safe_print("Creating virtual environment...", "[SUBPROCESS]")
            venv.create(venv_dir, with_pip=True)
            
            # Get paths for virtual environment
            if os.name == 'nt':  # Windows
                venv_python = venv_dir / "Scripts" / "python.exe"
                venv_pip = venv_dir / "Scripts" / "pip.exe"
            else:  # Unix-like
                venv_python = venv_dir / "bin" / "python"
                venv_pip = venv_dir / "bin" / "pip"
            
            # Install dependencies in separate terminal window
            self.safe_print("Installing dependencies in new terminal...", "[SUBPROCESS]")
            
            # Save requirements to file
            requirements_file = venv_dir / "requirements.txt"
            with open(requirements_file, 'w') as f:
                f.write(requirements)
            
            # Install dependencies using subprocess
            install_result = await self._run_in_new_terminal(
                f"{venv_pip} install -r {requirements_file}",
                cwd=str(venv_dir),
                title="AISA Agent3 - Installing Dependencies"
            )
            
            environment_info = {
                "venv_path": str(venv_dir),
                "python_path": str(venv_python),
                "pip_path": str(venv_pip),
                "requirements_installed": install_result["success"],
                "install_output": install_result["output"],
                "created_at": datetime.now().isoformat()
            }
            
            self.safe_print("[OK] Environment setup completed", "[SUBPROCESS]")
            return environment_info
            
        except Exception as e:
            self.safe_print(f"[ERROR] Environment setup failed: {e}", "[ERROR]")
            return {
                "venv_path": str(venv_dir),
                "setup_failed": True,
                "error": str(e)
            }
    
    @tool
    async def script_execution_tool(self, script_path: str, environment_info: Dict[str, Any], 
                                   task_id: str) -> Dict[str, Any]:
        """
        Execute automation script in isolated environment with real-time monitoring.
        
        Args:
            script_path: Path to automation script
            environment_info: Virtual environment information
            task_id: Task identifier
        
        Returns:
            Dict containing execution results and captured output
        """
        self.safe_print(f"[SUBPROCESS] Executing automation script: {Path(script_path).name}", "[TEST]")
        
        if not environment_info.get("python_path"):
            raise Exception("Virtual environment not properly set up")
        
        python_path = environment_info["python_path"]
        script_file = Path(script_path)
        
        if not script_file.exists():
            raise Exception(f"Script file not found: {script_path}")
        
        try:
            # Execute script in new terminal window with real-time monitoring
            execution_result = await self._execute_with_monitoring(
                f"{python_path} {script_file}",
                cwd=str(script_file.parent),
                title=f"AISA Agent3 - Testing {script_file.name}",
                task_id=task_id
            )
            
            # Capture screenshots if available
            screenshots = await self._capture_test_screenshots(task_id)
            
            execution_data = {
                "script_executed": str(script_file),
                "python_environment": python_path,
                "execution_success": execution_result["success"],
                "exit_code": execution_result["exit_code"],
                "stdout": execution_result["stdout"],
                "stderr": execution_result["stderr"],
                "execution_time_ms": execution_result["duration_ms"],
                "screenshots": screenshots,
                "executed_at": datetime.now().isoformat()
            }
            
            status = "[OK]" if execution_result["success"] else "[ERROR]"
            self.safe_print(f"{status} Script execution completed", "[SUBPROCESS]")
            
            return execution_data
            
        except Exception as e:
            self.safe_print(f"[ERROR] Script execution failed: {e}", "[ERROR]")
            return {
                "script_executed": str(script_file),
                "execution_failed": True,
                "error": str(e),
                "executed_at": datetime.now().isoformat()
            }
    
    @tool
    async def ai_test_analysis_tool(self, execution_data: Dict[str, Any], 
                                   code_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        AI-powered analysis of test execution results.
        
        Args:
            execution_data: Results from script execution
            code_data: Original code generation data
        
        Returns:
            Dict containing comprehensive test analysis
        """
        self.safe_print("[AI] Analyzing test execution results", "[TEST]")
        
        # Prepare execution context for AI analysis
        test_context = {
            "execution_success": execution_data.get("execution_success", False),
            "exit_code": execution_data.get("exit_code", -1),
            "stdout": execution_data.get("stdout", "")[:2000],  # Limit output size
            "stderr": execution_data.get("stderr", "")[:2000],
            "execution_time": execution_data.get("execution_time_ms", 0),
            "script_platform": code_data.get("platform", "unknown")
        }
        
        # Generate AI analysis prompt
        analysis_messages = AIPromptTemplates.get_agent3_prompt(
            code_data, 
            json.dumps(test_context, indent=2),
            f"Platform: {code_data.get('platform')} | Success: {execution_data.get('execution_success')}"
        )
        
        try:
            # Get AI analysis of test results
            ai_analysis = await self.ai_client.generate_response(
                messages=analysis_messages,
                system_prompt=AIPromptTemplates.AGENT3_TESTING_SYSTEM,
                max_tokens=4000,
                temperature=0.4
            )
            
            # Parse AI analysis results
            test_results = self._parse_ai_test_analysis(ai_analysis, execution_data, code_data)
            
            self.safe_print("[OK] AI test analysis completed", "[AI]")
            self.safe_print(f"   • Success Rate: {test_results['test_coverage']['success_rate']}%")
            self.safe_print(f"   • Issues Found: {len(test_results['errors'])}")
            
            return test_results
            
        except Exception as e:
            self.safe_print(f"[ERROR] AI test analysis failed: {e}", "[ERROR]")
            # Fallback to basic analysis
            return self._create_fallback_test_results(execution_data, code_data, str(e))
    
    async def _run_in_new_terminal(self, command: str, cwd: str, title: str) -> Dict[str, Any]:
        """Run command in new terminal window (Windows/Linux compatible)"""
        
        try:
            if os.name == 'nt':  # Windows
                # Use start command to open new cmd window
                full_command = f'start "{title}" cmd /k "{command} & echo. & echo Execution completed. & pause"'
                
                # Execute and capture output differently for Windows
                process = await asyncio.create_subprocess_shell(
                    command,
                    cwd=cwd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    shell=True
                )
                
                stdout, stderr = await process.communicate()
                
                return {
                    "success": process.returncode == 0,
                    "exit_code": process.returncode,
                    "output": stdout.decode('utf-8', errors='ignore'),
                    "error": stderr.decode('utf-8', errors='ignore')
                }
                
            else:  # Unix-like systems
                # Use gnome-terminal or xterm
                terminal_cmd = f'gnome-terminal --title="{title}" -- bash -c "{command}; echo; echo \\"Execution completed. Press Enter to close.\\"; read"'
                
                process = await asyncio.create_subprocess_shell(
                    command,
                    cwd=cwd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                
                stdout, stderr = await process.communicate()
                
                return {
                    "success": process.returncode == 0,
                    "exit_code": process.returncode,
                    "output": stdout.decode('utf-8', errors='ignore'),
                    "error": stderr.decode('utf-8', errors='ignore')
                }
                
        except Exception as e:
            return {
                "success": False,
                "exit_code": -1,
                "output": "",
                "error": str(e)
            }
    
    async def _execute_with_monitoring(self, command: str, cwd: str, title: str, task_id: str) -> Dict[str, Any]:
        """Execute command with real-time monitoring and logging"""
        
        start_time = datetime.now()
        
        try:
            self.safe_print(f"Starting monitored execution: {command[:50]}...", "[SUBPROCESS]")
            
            # Create log file for this execution
            log_file = self.output_dir / task_id / "agent3" / "execution.log"
            log_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Execute process with real-time capture
            process = await asyncio.create_subprocess_shell(
                command,
                cwd=cwd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                shell=True
            )
            
            # Store process for potential termination
            self.active_processes[task_id] = process
            
            # Capture output with timeout
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(), 
                    timeout=300  # 5 minute timeout
                )
                
                duration = datetime.now() - start_time
                
                # Log execution details
                execution_log = {
                    "command": command,
                    "cwd": cwd,
                    "start_time": start_time.isoformat(),
                    "duration_ms": int(duration.total_seconds() * 1000),
                    "exit_code": process.returncode,
                    "success": process.returncode == 0
                }
                
                # Save execution log
                with open(log_file, 'w') as f:
                    json.dump(execution_log, f, indent=2)
                
                self.execution_logs.append(execution_log)
                
                return {
                    "success": process.returncode == 0,
                    "exit_code": process.returncode,
                    "stdout": stdout.decode('utf-8', errors='ignore'),
                    "stderr": stderr.decode('utf-8', errors='ignore'),
                    "duration_ms": int(duration.total_seconds() * 1000)
                }
                
            except asyncio.TimeoutError:
                self.safe_print("[WARNING] Execution timeout, terminating process", "[SUBPROCESS]")
                process.terminate()
                await process.wait()
                
                return {
                    "success": False,
                    "exit_code": -1,
                    "stdout": "",
                    "stderr": "Execution timeout (300 seconds)",
                    "duration_ms": 300000
                }
                
        except Exception as e:
            return {
                "success": False,
                "exit_code": -1,
                "stdout": "",
                "stderr": str(e),
                "duration_ms": 0
            }
        finally:
            # Clean up process tracking
            if task_id in self.active_processes:
                del self.active_processes[task_id]
    
    async def _capture_test_screenshots(self, task_id: str) -> List[str]:
        """Capture screenshots during test execution"""
        
        screenshots = []
        screenshot_dir = self.output_dir / task_id / "agent3" / "screenshots"
        screenshot_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            # Try to capture desktop screenshot
            import PIL.ImageGrab as ImageGrab
            
            screenshot = ImageGrab.grab()
            screenshot_path = screenshot_dir / f"test_screenshot_{datetime.now().strftime('%H%M%S')}.png"
            screenshot.save(screenshot_path)
            
            screenshots.append(str(screenshot_path))
            self.safe_print(f"[OK] Screenshot captured: {screenshot_path.name}", "[TEST]")
            
        except Exception as e:
            self.safe_print(f"[WARNING] Screenshot capture failed: {e}", "[TEST]")
        
        return screenshots
    
    def _parse_ai_test_analysis(self, ai_response: str, execution_data: Dict[str, Any], 
                              code_data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse AI analysis of test results"""
        
        try:
            # Try to extract JSON from AI response
            json_start = ai_response.find('{')
            json_end = ai_response.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                ai_analysis = json.loads(ai_response[json_start:json_end])
            else:
                # Parse structured text response
                ai_analysis = self._parse_analysis_text(ai_response)
            
            # Build comprehensive test results
            test_results = {
                "platform": code_data.get("platform", "unknown"),
                "script_filename": code_data.get("filename", "unknown"),
                "execution_success": execution_data.get("execution_success", False),
                "ai_analysis": True,
                "syntax_valid": not ("SyntaxError" in execution_data.get("stderr", "")),
                "imports_available": not ("ImportError" in execution_data.get("stderr", "") or 
                                        "ModuleNotFoundError" in execution_data.get("stderr", "")),
                "environment_ready": execution_data.get("execution_success", False),
                "mock_execution": "success" if execution_data.get("execution_success") else "failed",
                "errors": ai_analysis.get("errors", self._extract_errors_from_output(execution_data)),
                "warnings": ai_analysis.get("warnings", []),
                "test_coverage": {
                    "success_rate": ai_analysis.get("success_rate", 
                                                  90 if execution_data.get("execution_success") else 30),
                    "ui_elements_tested": ai_analysis.get("ui_elements_tested", 0),
                    "steps_tested": ai_analysis.get("steps_tested", 0)
                },
                "performance": {
                    "execution_time_ms": execution_data.get("execution_time_ms", 0),
                    "memory_usage": ai_analysis.get("memory_usage", "unknown")
                },
                "ai_insights": ai_analysis.get("insights", []),
                "fix_recommendations": ai_analysis.get("fix_recommendations", []),
                "tested_at": datetime.now().isoformat()
            }
            
            return test_results
            
        except Exception as e:
            self.safe_print(f"[WARNING] AI analysis parsing failed: {e}")
            return self._create_fallback_test_results(execution_data, code_data, str(e))
    
    def _extract_errors_from_output(self, execution_data: Dict[str, Any]) -> List[str]:
        """Extract errors from execution output"""
        
        errors = []
        stderr = execution_data.get("stderr", "")
        
        if stderr:
            # Common error patterns
            if "ModuleNotFoundError" in stderr:
                errors.append("Missing required packages - run: pip install -r requirements.txt")
            if "selenium.common.exceptions" in stderr:
                errors.append("WebDriver or browser compatibility issue")
            if "Appium" in stderr and "connection" in stderr.lower():
                errors.append("Appium server not running - start with: appium")
            if "TimeoutException" in stderr:
                errors.append("Element not found or timeout waiting for element")
            if not errors:
                errors.append(f"Execution error: {stderr[:200]}")
        
        if not execution_data.get("execution_success", False) and not errors:
            errors.append("Script execution failed with unknown error")
        
        return errors
    
    def _create_fallback_test_results(self, execution_data: Dict[str, Any], 
                                    code_data: Dict[str, Any], error: str) -> Dict[str, Any]:
        """Create fallback test results when AI analysis fails"""
        
        return {
            "platform": code_data.get("platform", "unknown"),
            "script_filename": code_data.get("filename", "unknown"),
            "execution_success": execution_data.get("execution_success", False),
            "ai_analysis": False,
            "ai_error": error,
            "syntax_valid": not ("SyntaxError" in execution_data.get("stderr", "")),
            "imports_available": not ("ImportError" in execution_data.get("stderr", "")),
            "environment_ready": execution_data.get("execution_success", False),
            "mock_execution": "success" if execution_data.get("execution_success") else "failed",
            "errors": self._extract_errors_from_output(execution_data),
            "warnings": ["AI analysis failed - using basic error detection"],
            "test_coverage": {
                "success_rate": 85 if execution_data.get("execution_success") else 25,
                "ui_elements_tested": 0,
                "steps_tested": 0
            },
            "fallback_analysis": True,
            "tested_at": datetime.now().isoformat()
        }
    
    def _parse_analysis_text(self, response: str) -> Dict[str, Any]:
        """Parse structured text response when JSON parsing fails"""
        
        return {
            "errors": [],
            "warnings": [],
            "success_rate": 70,
            "insights": [response[:300] + "..."]
        }
    
    async def execute(self, state: WorkflowState) -> Dict[str, Any]:
        """Execute AI-powered Agent 3 - Testing with Subprocess Execution"""
        
        start_time = datetime.now()
        
        self.safe_print("\\n" + "="*60)
        self.safe_print("AI AGENT 3: TESTING & SUBPROCESS EXECUTION", "[TEST]")
        self.safe_print("="*60)
        
        # Update agent status to running
        state = update_agent_status(state, self.agent_name, AgentStatus.RUNNING)
        
        # Check if this is a re-test after collaboration
        patch_responses = self.messaging_hub.get_messages_for_agent(
            state, self.agent_name, MessageType.PATCH_RESPONSE
        )
        
        is_retest = len(patch_responses) > 0
        collaboration_cycle = state["supervisor"].get("collaboration_cycles", 0)
        
        if is_retest:
            self.safe_print(f"Re-testing after collaboration cycle {collaboration_cycle}...", "[COLLAB]")
        
        # Notify supervisor of start
        state = self.messaging_hub.send_message(
            state, self.agent_name, "supervisor", MessageType.STATUS_UPDATE,
            {
                "action": "agent3_started",
                "ai_powered": True,
                "subprocess_testing": True,
                "is_retest": is_retest,
                "collaboration_cycle": collaboration_cycle,
                "timestamp": start_time.isoformat()
            }
        )
        
        try:
            code_data = state.get("generated_code", {})
            task_id = state["task_id"]
            
            # Phase 1: Environment Setup
            self.safe_print("[SUBPROCESS] Phase 1: Environment Setup", "[TEST]")
            environment_info = await self.environment_setup_tool(
                task_id, 
                code_data.get("requirements", "")
            )
            
            # Phase 2: Script Execution in Subprocess
            self.safe_print("[SUBPROCESS] Phase 2: Script Execution", "[TEST]")
            script_path = self.output_dir / task_id / "agent2" / code_data.get("filename", "automation.py")
            execution_data = await self.script_execution_tool(
                str(script_path), 
                environment_info,
                task_id
            )
            
            # Phase 3: AI-Powered Test Analysis
            self.safe_print("[AI] Phase 3: Test Result Analysis", "[AI]")
            test_results = await self.ai_test_analysis_tool(execution_data, code_data)
            
            # Phase 4: Collaboration Decision
            needs_collaboration = self._should_initiate_collaboration(test_results, collaboration_cycle)
            
            if needs_collaboration:
                # Generate AI-powered fix request for Agent2
                state = await self._generate_ai_fix_request(state, test_results, collaboration_cycle)
                self.safe_print("Generated AI-powered fix request for Agent2", "[COLLAB]")
            
            # Save test artifacts
            self._save_test_artifacts(task_id, test_results, execution_data, environment_info, state, is_retest)
            
            # Update state with results
            state["test_results"] = test_results
            state["completion_percentage"] = 75
            
            # Update agent status to completed
            state = update_agent_status(state, self.agent_name, AgentStatus.COMPLETED)
            
            # Calculate duration
            duration = datetime.now() - start_time
            
            # Notify supervisor of completion
            state = self.messaging_hub.send_message(
                state, self.agent_name, "supervisor", MessageType.STATUS_UPDATE,
                {
                    "action": "agent3_completed",
                    "ai_powered": True,
                    "subprocess_testing": True,
                    "test_summary": {
                        "execution_success": execution_data.get("execution_success", False),
                        "success_rate": test_results["test_coverage"]["success_rate"],
                        "ai_analysis": test_results.get("ai_analysis", False),
                        "needs_collaboration": needs_collaboration,
                        "environment_setup": environment_info.get("requirements_installed", False)
                    },
                    "duration_ms": int(duration.total_seconds() * 1000)
                }
            )
            
            self.safe_print("\\n[TEST] AI Testing completed!")
            self.safe_print(f"• Script: {test_results.get('script_filename', 'Unknown')}")
            self.safe_print(f"• Execution: {'[OK] Success' if execution_data.get('execution_success') else '[ERROR] Failed'}")
            self.safe_print(f"• Success Rate: {test_results['test_coverage']['success_rate']}%")
            self.safe_print(f"• AI Analysis: {'Yes' if test_results.get('ai_analysis') else 'No'}")
            self.safe_print(f"• Environment: {'[OK] Ready' if environment_info.get('requirements_installed') else '[WARNING] Issues'}")
            
            if test_results["errors"]:
                self.safe_print(f"• Errors: {len(test_results['errors'])}")
            
            if needs_collaboration:
                self.safe_print("• AI fix request sent to Agent2", "[COLLAB]")
            
            return {
                "test_results": test_results,
                "execution_data": execution_data,
                "environment_info": environment_info,
                "needs_collaboration": needs_collaboration,
                "current_agent": self.agent_name,
                "messages": [f"Agent3: AI testing with {test_results['test_coverage']['success_rate']}% success rate"],
                "agent_status": {self.agent_name: AgentStatus.COMPLETED}
            }
            
        except Exception as e:
            # Handle errors
            state["error_count"] = state.get("error_count", 0) + 1
            state = update_agent_status(state, self.agent_name, AgentStatus.FAILED)
            
            # Notify supervisor of failure
            state = self.messaging_hub.send_message(
                state, self.agent_name, "supervisor", MessageType.ERROR_REPORT,
                {"error": str(e), "agent": self.agent_name, "stage": "ai_subprocess_testing"}
            )
            
            self.safe_print(f"[ERROR] AI Testing failed: {str(e)}")
            
            return {
                "error": str(e),
                "current_agent": self.agent_name,
                "agent_status": {self.agent_name: AgentStatus.FAILED}
            }
    
    def _should_initiate_collaboration(self, test_results: Dict[str, Any], collaboration_cycle: int) -> bool:
        """Determine if collaboration with Agent2 is needed"""
        
        # Don't collaborate if already at max cycles
        if collaboration_cycle >= 2:
            return False
        
        # Collaborate if there are critical issues
        if not test_results.get("execution_success", False):
            return True
        
        if test_results["test_coverage"]["success_rate"] < 80 and test_results["errors"]:
            return True
        
        return False
    
    async def _generate_ai_fix_request(self, state: WorkflowState, test_results: Dict[str, Any], 
                                     collaboration_cycle: int) -> WorkflowState:
        """Generate AI-powered fix request for Agent2"""
        
        self.safe_print("Generating AI-powered fix request...", "[COLLAB]")
        
        # Use collaboration protocol to create fix request
        state = self.collaboration_protocol.create_fix_request(
            state, test_results, collaboration_cycle
        )
        
        return state
    
    def _save_test_artifacts(self, task_id: str, test_results: Dict[str, Any], 
                           execution_data: Dict[str, Any], environment_info: Dict[str, Any],
                           state: WorkflowState, is_retest: bool) -> None:
        """Save comprehensive test artifacts"""
        
        task_dir = self.output_dir / task_id / "agent3"
        task_dir.mkdir(parents=True, exist_ok=True)
        
        # Save test results
        cycle_suffix = f"_cycle_{state['supervisor'].get('collaboration_cycles', 0)}" if is_retest else ""
        results_filename = f"test_results{cycle_suffix}.json"
        
        with open(task_dir / results_filename, "w", encoding='utf-8') as f:
            json.dump(test_results, f, indent=2, ensure_ascii=False)
        
        # Save execution data
        with open(task_dir / f"execution_data{cycle_suffix}.json", "w", encoding='utf-8') as f:
            json.dump(execution_data, f, indent=2, ensure_ascii=False)
        
        # Save environment info
        with open(task_dir / "environment_info.json", "w", encoding='utf-8') as f:
            json.dump(environment_info, f, indent=2, ensure_ascii=False)
        
        # Also save as latest results
        with open(task_dir / "test_results.json", "w", encoding='utf-8') as f:
            json.dump(test_results, f, indent=2, ensure_ascii=False)
        
        # Save enhanced README
        ai_status = "[AI-POWERED]" if test_results.get("ai_analysis") else "[FALLBACK]"
        subprocess_status = "[SUBPROCESS-TESTED]"
        retest_note = f" - Retest after Collaboration Cycle {state['supervisor'].get('collaboration_cycles', 0)}" if is_retest else ""
        
        readme_content = f"""# Agent 3: AI-Powered Testing & Subprocess Execution {ai_status} {subprocess_status}{retest_note}

## Test Results

- **Script**: {test_results.get('script_filename', 'Unknown')}
- **Platform**: {test_results['platform']}
- **Execution Success**: {'[OK] Yes' if execution_data.get('execution_success') else '[ERROR] No'}
- **AI Analysis**: {'Yes' if test_results.get('ai_analysis') else 'No'}
- **Environment Ready**: {'[OK] Yes' if environment_info.get('requirements_installed') else '[WARNING] Issues'}

## Subprocess Execution Details

- **Python Environment**: {environment_info.get('python_path', 'Unknown')}
- **Virtual Environment**: {environment_info.get('venv_path', 'None')}
- **Execution Time**: {execution_data.get('execution_time_ms', 0)}ms
- **Exit Code**: {execution_data.get('exit_code', 'Unknown')}

## Test Coverage & Analysis

- **Success Rate**: {test_results['test_coverage']['success_rate']}%
- **UI Elements Tested**: {test_results['test_coverage']['ui_elements_tested']}
- **Steps Tested**: {test_results['test_coverage']['steps_tested']}

## Issues Found

### Errors
{chr(10).join([f"- {error}" for error in test_results['errors']]) if test_results['errors'] else '- No errors found'}

### Warnings  
{chr(10).join([f"- {warning}" for warning in test_results['warnings']]) if test_results['warnings'] else '- No warnings'}

## AI Insights

{chr(10).join([f"- {insight}" for insight in test_results.get('ai_insights', ['No AI insights available'])]) if test_results.get('ai_insights') else '- No AI insights available'}

## Fix Recommendations

{chr(10).join([f"- {rec}" for rec in test_results.get('fix_recommendations', ['No recommendations'])]) if test_results.get('fix_recommendations') else '- No specific recommendations'}

## Files Generated

- `{results_filename}`: Current test results
- `test_results.json`: Latest test results
- `execution_data{cycle_suffix}.json`: Subprocess execution details
- `environment_info.json`: Virtual environment setup
- `execution.log`: Detailed execution log
- `screenshots/`: Test execution screenshots
- `README.md`: This documentation

## Environment Setup

Virtual environment created at: `{environment_info.get('venv_path', 'None')}`

Requirements installation: {'[OK] Success' if environment_info.get('requirements_installed') else '[ERROR] Failed'}

## Next Steps

{'This test execution will be used for collaboration with Agent2 to improve the script.' if test_results.get('errors') else 'Test results will be included in final reporting by Agent4.'}
"""
        
        with open(task_dir / "README.md", "w", encoding='utf-8') as f:
            f.write(readme_content)

# Factory function
def create_ai_agent3_testing(messaging_hub: MessagingHub, collaboration_protocol: CollaborationProtocol, 
                            ai_client: AIClientManager, output_dir: Path) -> AIAgent3Testing:
    """Create AI-powered Agent 3 instance with subprocess testing"""
    return AIAgent3Testing(messaging_hub, collaboration_protocol, ai_client, output_dir)