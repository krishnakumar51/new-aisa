"""
Terminal Manager - AISA Framework
Process management and terminal command execution with comprehensive logging
"""

import asyncio
import logging
import os
import subprocess
import sys
import time
import signal
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple, Union

# Process management imports
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    print("⚠️ psutil not available - limited process monitoring")

logger = logging.getLogger(__name__)

class TerminalManager:
    """
    Enhanced terminal manager for executing commands and managing processes.
    
    Features:
    - Asynchronous and synchronous command execution
    - Process monitoring and management
    - Output streaming and logging
    - Timeout handling and process cleanup
    - Virtual environment support
    - Cross-platform compatibility
    """
    
    def __init__(self, working_directory: Optional[str] = None):
        self.working_directory = Path(working_directory) if working_directory else Path.cwd()
        self.active_processes: Dict[str, subprocess.Popen] = {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
        # Platform-specific settings
        self.is_windows = sys.platform.startswith('win')
        self.shell = self.is_windows
        
        self.logger.info(f"🖥️ Terminal manager initialized for {sys.platform}")
    
    async def execute_command_async(
        self,
        command: Union[str, List[str]],
        timeout: Optional[int] = 30,
        capture_output: bool = True,
        stream_output: bool = False,
        working_directory: Optional[str] = None,
        environment: Optional[Dict[str, str]] = None,
        process_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute command asynchronously with comprehensive monitoring.
        
        Args:
            command: Command string or list of command arguments
            timeout: Execution timeout in seconds
            capture_output: Whether to capture stdout/stderr
            stream_output: Whether to stream output in real-time
            working_directory: Command working directory
            environment: Environment variables
            process_name: Name for process tracking
            
        Returns:
            Execution result with output, return code, and metadata
        """
        
        execution_id = process_name or f"cmd_{int(time.time())}"
        start_time = time.time()
        
        self.logger.info(f"🚀 Executing async command: {execution_id}")
        
        try:
            # Prepare command
            if isinstance(command, str):
                cmd_list = command.split() if not self.shell else command
            else:
                cmd_list = command
            
            # Prepare environment
            cmd_env = os.environ.copy()
            if environment:
                cmd_env.update(environment)
            
            # Prepare working directory
            cmd_cwd = working_directory or str(self.working_directory)
            
            # Create process
            if capture_output:
                process = await asyncio.create_subprocess_exec(
                    *cmd_list if not self.shell else [cmd_list],
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    cwd=cmd_cwd,
                    env=cmd_env
                )
            else:
                process = await asyncio.create_subprocess_exec(
                    *cmd_list if not self.shell else [cmd_list],
                    cwd=cmd_cwd,
                    env=cmd_env
                )
            
            # Store process for tracking
            self.active_processes[execution_id] = process
            
            # Execute with timeout
            try:
                if stream_output and capture_output:
                    stdout_data, stderr_data = await self._stream_process_output(
                        process, timeout, execution_id
                    )
                else:
                    stdout_data, stderr_data = await asyncio.wait_for(
                        process.communicate(), timeout=timeout
                    )
                
                return_code = process.returncode
                
            except asyncio.TimeoutError:
                self.logger.warning(f"⏰ Command timeout: {execution_id}")
                
                # Terminate process
                try:
                    process.terminate()
                    await asyncio.wait_for(process.wait(), timeout=5)
                except asyncio.TimeoutError:
                    process.kill()
                    await process.wait()
                
                return {
                    "success": False,
                    "return_code": -1,
                    "stdout": "",
                    "stderr": "Command timed out",
                    "execution_time": time.time() - start_time,
                    "timeout": True,
                    "execution_id": execution_id
                }
            
            # Clean up process tracking
            if execution_id in self.active_processes:
                del self.active_processes[execution_id]
            
            # Process output
            stdout_str = stdout_data.decode('utf-8', errors='ignore') if stdout_data else ""
            stderr_str = stderr_data.decode('utf-8', errors='ignore') if stderr_data else ""
            
            execution_time = time.time() - start_time
            success = return_code == 0
            
            self.logger.info(f"✅ Command {'succeeded' if success else 'failed'}: {execution_id} ({execution_time:.2f}s)")
            
            return {
                "success": success,
                "return_code": return_code,
                "stdout": stdout_str,
                "stderr": stderr_str,
                "execution_time": execution_time,
                "timeout": False,
                "execution_id": execution_id,
                "command": command,
                "working_directory": cmd_cwd
            }
            
        except Exception as e:
            self.logger.error(f"❌ Command execution failed: {execution_id} - {str(e)}")
            
            # Clean up
            if execution_id in self.active_processes:
                del self.active_processes[execution_id]
            
            return {
                "success": False,
                "return_code": -1,
                "stdout": "",
                "stderr": str(e),
                "execution_time": time.time() - start_time,
                "timeout": False,
                "execution_id": execution_id,
                "error": str(e)
            }
    
    def execute_command_sync(
        self,
        command: Union[str, List[str]],
        timeout: Optional[int] = 30,
        capture_output: bool = True,
        working_directory: Optional[str] = None,
        environment: Optional[Dict[str, str]] = None,
        process_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute command synchronously.
        
        Args:
            command: Command to execute
            timeout: Execution timeout
            capture_output: Whether to capture output
            working_directory: Command working directory
            environment: Environment variables
            process_name: Process name for tracking
            
        Returns:
            Execution result
        """
        
        execution_id = process_name or f"sync_cmd_{int(time.time())}"
        start_time = time.time()
        
        self.logger.info(f"🔄 Executing sync command: {execution_id}")
        
        try:
            # Prepare command
            if isinstance(command, str):
                cmd_list = command.split() if not self.shell else command
            else:
                cmd_list = command
            
            # Prepare environment
            cmd_env = os.environ.copy()
            if environment:
                cmd_env.update(environment)
            
            # Prepare working directory
            cmd_cwd = working_directory or str(self.working_directory)
            
            # Execute command
            if capture_output:
                result = subprocess.run(
                    cmd_list,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    cwd=cmd_cwd,
                    env=cmd_env,
                    shell=self.shell
                )
            else:
                result = subprocess.run(
                    cmd_list,
                    timeout=timeout,
                    cwd=cmd_cwd,
                    env=cmd_env,
                    shell=self.shell
                )
            
            execution_time = time.time() - start_time
            success = result.returncode == 0
            
            self.logger.info(f"✅ Sync command {'succeeded' if success else 'failed'}: {execution_id} ({execution_time:.2f}s)")
            
            return {
                "success": success,
                "return_code": result.returncode,
                "stdout": getattr(result, 'stdout', '') or '',
                "stderr": getattr(result, 'stderr', '') or '',
                "execution_time": execution_time,
                "timeout": False,
                "execution_id": execution_id,
                "command": command,
                "working_directory": cmd_cwd
            }
            
        except subprocess.TimeoutExpired:
            self.logger.warning(f"⏰ Sync command timeout: {execution_id}")
            return {
                "success": False,
                "return_code": -1,
                "stdout": "",
                "stderr": "Command timed out",
                "execution_time": time.time() - start_time,
                "timeout": True,
                "execution_id": execution_id
            }
            
        except Exception as e:
            self.logger.error(f"❌ Sync command execution failed: {execution_id} - {str(e)}")
            return {
                "success": False,
                "return_code": -1,
                "stdout": "",
                "stderr": str(e),
                "execution_time": time.time() - start_time,
                "timeout": False,
                "execution_id": execution_id,
                "error": str(e)
            }
    
    async def execute_in_venv(
        self,
        venv_path: Union[str, Path],
        command: Union[str, List[str]],
        timeout: Optional[int] = 60,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute command in virtual environment.
        
        Args:
            venv_path: Path to virtual environment
            command: Command to execute
            timeout: Execution timeout
            **kwargs: Additional arguments for execute_command_async
            
        Returns:
            Execution result
        """
        
        venv_path = Path(venv_path)
        
        # Determine Python executable path
        if self.is_windows:
            python_exe = venv_path / "Scripts" / "python.exe"
            activate_script = venv_path / "Scripts" / "activate.bat"
        else:
            python_exe = venv_path / "bin" / "python"
            activate_script = venv_path / "bin" / "activate"
        
        if not python_exe.exists():
            return {
                "success": False,
                "error": f"Python executable not found in venv: {python_exe}",
                "return_code": -1
            }
        
        # Prepare command with virtual environment
        if isinstance(command, str):
            # Execute command using venv python
            if command.startswith('python '):
                venv_command = command.replace('python ', f'"{python_exe}" ', 1)
            else:
                venv_command = f'"{python_exe}" -c "{command}"'
        else:
            # List command - replace python with venv python
            venv_command = command.copy()
            if venv_command[0] == 'python':
                venv_command[0] = str(python_exe)
        
        self.logger.info(f"🐍 Executing in venv: {venv_path}")
        
        # Set up venv environment
        venv_env = {
            "VIRTUAL_ENV": str(venv_path),
            "PATH": f"{venv_path / ('Scripts' if self.is_windows else 'bin')}{os.pathsep}{os.environ.get('PATH', '')}"
        }
        
        # Merge with existing environment
        environment = kwargs.get('environment', {})
        environment.update(venv_env)
        kwargs['environment'] = environment
        
        return await self.execute_command_async(
            venv_command, 
            timeout=timeout, 
            **kwargs
        )
    
    async def install_packages(
        self,
        packages: List[str],
        venv_path: Optional[Union[str, Path]] = None,
        timeout: int = 300,
        upgrade: bool = False
    ) -> Dict[str, Any]:
        """
        Install Python packages with pip.
        
        Args:
            packages: List of packages to install
            venv_path: Virtual environment path (optional)
            timeout: Installation timeout
            upgrade: Whether to upgrade existing packages
            
        Returns:
            Installation results
        """
        
        installation_results = {
            "success": True,
            "packages": packages,
            "results": [],
            "failures": [],
            "total_time": 0
        }
        
        start_time = time.time()
        
        for package in packages:
            self.logger.info(f"📦 Installing package: {package}")
            
            # Build pip install command
            pip_cmd = ["python", "-m", "pip", "install"]
            if upgrade:
                pip_cmd.append("--upgrade")
            pip_cmd.append(package)
            
            # Execute installation
            if venv_path:
                result = await self.execute_in_venv(
                    venv_path, 
                    pip_cmd, 
                    timeout=timeout,
                    process_name=f"pip_install_{package.replace('=', '_').replace('>', '_')}"
                )
            else:
                result = await self.execute_command_async(
                    pip_cmd, 
                    timeout=timeout,
                    process_name=f"pip_install_{package.replace('=', '_').replace('>', '_')}"
                )
            
            # Process result
            package_result = {
                "package": package,
                "success": result["success"],
                "execution_time": result["execution_time"],
                "stdout": result["stdout"],
                "stderr": result["stderr"]
            }
            
            installation_results["results"].append(package_result)
            
            if not result["success"]:
                installation_results["failures"].append(package)
                installation_results["success"] = False
                self.logger.error(f"❌ Failed to install {package}: {result['stderr']}")
            else:
                self.logger.info(f"✅ Successfully installed {package}")
        
        installation_results["total_time"] = time.time() - start_time
        installation_results["success_rate"] = (len(packages) - len(installation_results["failures"])) / len(packages)
        
        return installation_results
    
    async def monitor_process(
        self,
        process_id: Union[int, str],
        monitoring_duration: int = 60,
        sample_interval: int = 5
    ) -> Dict[str, Any]:
        """
        Monitor process resource usage.
        
        Args:
            process_id: Process ID or execution ID
            monitoring_duration: How long to monitor (seconds)
            sample_interval: Sampling interval (seconds)
            
        Returns:
            Process monitoring data
        """
        
        if not PSUTIL_AVAILABLE:
            return {
                "success": False,
                "error": "psutil not available for process monitoring"
            }
        
        monitoring_data = {
            "process_id": process_id,
            "samples": [],
            "peak_memory": 0,
            "peak_cpu": 0,
            "average_memory": 0,
            "average_cpu": 0
        }
        
        try:
            # Get process object
            if isinstance(process_id, str) and process_id in self.active_processes:
                proc = psutil.Process(self.active_processes[process_id].pid)
            else:
                proc = psutil.Process(int(process_id))
            
            # Monitor process
            samples = []
            start_time = time.time()
            
            while time.time() - start_time < monitoring_duration:
                try:
                    if not proc.is_running():
                        break
                    
                    # Collect metrics
                    cpu_percent = proc.cpu_percent()
                    memory_info = proc.memory_info()
                    memory_mb = memory_info.rss / 1024 / 1024  # Convert to MB
                    
                    sample = {
                        "timestamp": datetime.now().isoformat(),
                        "cpu_percent": cpu_percent,
                        "memory_mb": memory_mb,
                        "status": proc.status()
                    }
                    
                    samples.append(sample)
                    monitoring_data["samples"] = samples
                    
                    # Update peaks
                    monitoring_data["peak_memory"] = max(monitoring_data["peak_memory"], memory_mb)
                    monitoring_data["peak_cpu"] = max(monitoring_data["peak_cpu"], cpu_percent)
                    
                    await asyncio.sleep(sample_interval)
                    
                except psutil.NoSuchProcess:
                    break
            
            # Calculate averages
            if samples:
                monitoring_data["average_memory"] = sum(s["memory_mb"] for s in samples) / len(samples)
                monitoring_data["average_cpu"] = sum(s["cpu_percent"] for s in samples) / len(samples)
            
            monitoring_data["success"] = True
            monitoring_data["samples_collected"] = len(samples)
            
            return monitoring_data
            
        except Exception as e:
            self.logger.error(f"❌ Process monitoring failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "process_id": process_id
            }
    
    def terminate_process(self, process_id: Union[str, int], force: bool = False) -> bool:
        """
        Terminate a running process.
        
        Args:
            process_id: Process ID or execution ID
            force: Whether to force kill the process
            
        Returns:
            True if process was terminated successfully
        """
        
        try:
            # Handle execution ID
            if isinstance(process_id, str) and process_id in self.active_processes:
                process = self.active_processes[process_id]
                
                if force:
                    process.kill()
                else:
                    process.terminate()
                
                # Wait for termination
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                
                del self.active_processes[process_id]
                self.logger.info(f"✅ Process terminated: {process_id}")
                return True
            
            # Handle PID
            elif isinstance(process_id, int) and PSUTIL_AVAILABLE:
                proc = psutil.Process(process_id)
                
                if force:
                    proc.kill()
                else:
                    proc.terminate()
                
                proc.wait(timeout=10)
                self.logger.info(f"✅ Process terminated: {process_id}")
                return True
            
            else:
                self.logger.warning(f"⚠️ Process not found or not manageable: {process_id}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Process termination failed: {str(e)}")
            return False
    
    def cleanup_all_processes(self) -> Dict[str, bool]:
        """
        Clean up all tracked processes.
        
        Returns:
            Dictionary of cleanup results per process
        """
        
        cleanup_results = {}
        
        for execution_id in list(self.active_processes.keys()):
            result = self.terminate_process(execution_id, force=True)
            cleanup_results[execution_id] = result
        
        self.logger.info(f"🧹 Cleaned up {len(cleanup_results)} processes")
        return cleanup_results
    
    def get_active_processes(self) -> Dict[str, Dict[str, Any]]:
        """Get information about active processes"""
        
        active_info = {}
        
        for execution_id, process in self.active_processes.items():
            try:
                if PSUTIL_AVAILABLE:
                    proc = psutil.Process(process.pid)
                    process_info = {
                        "pid": process.pid,
                        "status": proc.status(),
                        "cpu_percent": proc.cpu_percent(),
                        "memory_mb": proc.memory_info().rss / 1024 / 1024,
                        "create_time": datetime.fromtimestamp(proc.create_time()).isoformat()
                    }
                else:
                    process_info = {
                        "pid": process.pid,
                        "status": "running" if process.poll() is None else "finished"
                    }
                
                active_info[execution_id] = process_info
                
            except Exception as e:
                active_info[execution_id] = {
                    "error": str(e),
                    "pid": getattr(process, 'pid', 'unknown')
                }
        
        return active_info
    
    # Private helper methods
    
    async def _stream_process_output(
        self, 
        process: asyncio.subprocess.Process, 
        timeout: Optional[int],
        execution_id: str
    ) -> Tuple[bytes, bytes]:
        """Stream process output with real-time logging"""
        
        stdout_data = b""
        stderr_data = b""
        
        async def read_stream(stream, prefix, data_collector):
            while True:
                try:
                    line = await stream.readline()
                    if not line:
                        break
                    
                    line_str = line.decode('utf-8', errors='ignore').strip()
                    if line_str:
                        self.logger.info(f"📝 [{execution_id}] {prefix}: {line_str}")
                    
                    data_collector.append(line)
                    
                except Exception as e:
                    self.logger.error(f"❌ Stream reading error: {str(e)}")
                    break
        
        stdout_lines = []
        stderr_lines = []
        
        # Start reading both streams
        tasks = []
        if process.stdout:
            tasks.append(read_stream(process.stdout, "STDOUT", stdout_lines))
        if process.stderr:
            tasks.append(read_stream(process.stderr, "STDERR", stderr_lines))
        
        # Wait for process completion or timeout
        try:
            if timeout:
                await asyncio.wait_for(
                    asyncio.gather(*tasks, process.wait()),
                    timeout=timeout
                )
            else:
                await asyncio.gather(*tasks, process.wait())
        except asyncio.TimeoutError:
            # Cancel stream reading tasks
            for task in tasks:
                if not task.done():
                    task.cancel()
            raise
        
        # Combine output
        stdout_data = b''.join(stdout_lines)
        stderr_data = b''.join(stderr_lines)
        
        return stdout_data, stderr_data

# Global terminal manager instance
_terminal_manager: Optional[TerminalManager] = None

def get_terminal_manager(working_directory: Optional[str] = None) -> TerminalManager:
    """Get global terminal manager instance"""
    
    global _terminal_manager
    if _terminal_manager is None:
        _terminal_manager = TerminalManager(working_directory)
    
    return _terminal_manager

if __name__ == "__main__":
    # Test terminal manager
    async def test_terminal_manager():
        print("🧪 Testing Terminal Manager...")
        
        manager = TerminalManager()
        
        # Test sync command
        result = manager.execute_command_sync(["python", "--version"])
        print(f"✅ Sync command: {result['success']}")
        print(f"   Output: {result['stdout'].strip()}")
        
        # Test async command
        result = await manager.execute_command_async(["python", "-c", "print('Hello from async!')"])
        print(f"✅ Async command: {result['success']}")
        print(f"   Output: {result['stdout'].strip()}")
        
        # Test package installation (dry run)
        print("📦 Package installation test (skipped in demo)")
        
        # Cleanup
        cleanup_result = manager.cleanup_all_processes()
        print(f"🧹 Cleanup completed: {len(cleanup_result)} processes")
        
        print("🎉 Terminal Manager testing completed!")
    
    asyncio.run(test_terminal_manager())