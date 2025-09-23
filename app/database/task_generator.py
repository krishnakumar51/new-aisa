"""
Sequential Task Generator - AISA Framework
Manages sequential task numbering and output structure creation
"""

import logging
from datetime import datetime
from typing import Union, Dict, Any, List, Optional
from pathlib import Path

# Import database manager
try:
    from app.database.database_manager import DatabaseManager
    DATABASE_AVAILABLE = True
except ImportError:
    DATABASE_AVAILABLE = False

# Import output structure manager
try:
    from app.utils.output_structure_manager import OutputStructureManager
    OUTPUT_MANAGER_AVAILABLE = True
except ImportError:
    OUTPUT_MANAGER_AVAILABLE = False

logger = logging.getLogger(__name__)

class SequentialTaskGenerator:
    """
    Sequential task generator with output structure management.
    
    Handles:
    - Sequential task number generation
    - Database task creation
    - Output directory structure creation
    - Task metadata management
    """
    
    def __init__(self, database_manager: Optional['DatabaseManager'] = None):
        self.db_manager = database_manager
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
    async def create_new_task(
        self,
        instruction: str,
        platform: str,
        pdf_content: Optional[bytes] = None,
        screenshots: Optional[List[bytes]] = None,
        additional_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create new automation task with sequential numbering.
        
        Args:
            instruction: User automation instruction
            platform: Target platform ('web', 'mobile', 'auto-detect')
            pdf_content: Optional PDF document content
            screenshots: Optional screenshot data
            additional_metadata: Optional additional task metadata
            
        Returns:
            Task creation result with task_id, seq_no, and output directories
        """
        
        self.logger.info(f"🆕 Creating new automation task...")
        self.logger.info(f"   Platform: {platform}")
        self.logger.info(f"   PDF content: {len(pdf_content) if pdf_content else 0} bytes")
        self.logger.info(f"   Screenshots: {len(screenshots) if screenshots else 0}")
        
        try:
            # Prepare task data
            task_data = {
                "instruction": instruction,
                "platform": platform,
                "pdf_content": pdf_content,
                "screenshots": screenshots or [],
                "additional_metadata": additional_metadata or {}
            }
            
            # Generate task ID and seq_no
            if self.db_manager and DATABASE_AVAILABLE:
                # Use database for task creation
                task_result = await self._create_database_task(task_data)
            else:
                # Use in-memory task creation for development
                task_result = await self._create_memory_task(task_data)
            
            # Create output directory structure
            if OUTPUT_MANAGER_AVAILABLE and task_result["success"]:
                output_result = await self._create_output_structure(task_result["seq_no"])
                task_result.update(output_result)
            else:
                self.logger.warning("⚠️ Output structure manager not available")
                task_result["output_directories"] = {}
            
            self.logger.info(f"✅ Task created successfully: ID={task_result.get('task_id')}, Seq={task_result.get('seq_no')}")
            return task_result
            
        except Exception as e:
            self.logger.error(f"❌ Task creation failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "instruction": instruction,
                "platform": platform,
                "created_at": datetime.now().isoformat()
            }
    
    async def _create_database_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create task using database manager"""
        
        try:
            # Generate thread and checkpoint IDs
            timestamp = int(datetime.now().timestamp())
            thread_id = f"thread_{timestamp}"
            checkpoint_id = f"checkpoint_{timestamp}_initial"
            
            # Create task in database
            task_id = await self.db_manager.create_task_with_langgraph(
                instruction=task_data["instruction"],
                platform=task_data["platform"],
                additional_data={
                    "pdf_content": task_data.get("pdf_content"),
                    "screenshots": task_data.get("screenshots", []),
                    "metadata": task_data.get("additional_metadata", {})
                },
                thread_id=thread_id,
                checkpoint_id=checkpoint_id
            )
            
            # Get seq_no from database
            task_info = await self.db_manager.get_task_by_seq_no(task_id)  # Note: This needs to be fixed in db_manager
            if not task_info:
                # Fallback: get seq_no from task_id (temporary)
                seq_no = task_id
            else:
                seq_no = task_info.get("seq_no", task_id)
            
            return {
                "success": True,
                "task_id": task_id,
                "seq_no": seq_no,
                "thread_id": thread_id,
                "checkpoint_id": checkpoint_id,
                "storage_type": "database",
                "created_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"❌ Database task creation failed: {str(e)}")
            raise
    
    async def _create_memory_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create task using in-memory storage (development fallback)"""
        
        try:
            # Simple sequential numbering for development
            import time
            task_id = int(time.time())
            seq_no = task_id % 10000  # Keep seq_no manageable
            
            thread_id = f"thread_{task_id}"
            checkpoint_id = f"checkpoint_{task_id}_initial"
            
            self.logger.warning("⚠️ Using in-memory task creation (development mode)")
            
            return {
                "success": True,
                "task_id": task_id,
                "seq_no": seq_no,
                "thread_id": thread_id,
                "checkpoint_id": checkpoint_id,
                "storage_type": "memory",
                "created_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"❌ Memory task creation failed: {str(e)}")
            raise
    
    async def _create_output_structure(self, seq_no: int) -> Dict[str, Any]:
        """Create output directory structure for task"""
        
        try:
            output_manager = OutputStructureManager(seq_no)
            directories = output_manager.create_complete_structure()
            
            self.logger.info(f"📁 Created output structure: {len(directories)} directories")
            
            return {
                "output_directories": directories,
                "output_base_path": str(output_manager.base_path),
                "structure_created": True
            }
            
        except Exception as e:
            self.logger.error(f"❌ Output structure creation failed: {str(e)}")
            return {
                "output_directories": {},
                "structure_created": False,
                "structure_error": str(e)
            }
    
    async def get_task_info(self, task_identifier: Union[int, str]) -> Optional[Dict[str, Any]]:
        """
        Get task information by task_id or seq_no.
        
        Args:
            task_identifier: Task ID or sequential number
            
        Returns:
            Task information or None if not found
        """
        
        try:
            if self.db_manager and DATABASE_AVAILABLE:
                # Try to get by seq_no first (assuming it's the more common case)
                if isinstance(task_identifier, int):
                    task_info = await self.db_manager.get_task_by_seq_no(task_identifier)
                    if task_info:
                        return task_info
                
                # Could add get_task_by_id method to database_manager if needed
                self.logger.warning(f"⚠️ Task {task_identifier} not found in database")
                return None
            else:
                self.logger.warning("⚠️ Database manager not available for task lookup")
                return None
                
        except Exception as e:
            self.logger.error(f"❌ Task lookup failed: {str(e)}")
            return None
    
    async def update_task_progress(
        self,
        task_id: int,
        workflow_status: str,
        current_agent: Optional[str] = None,
        progress_data: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Update task progress and status.
        
        Args:
            task_id: Database task ID
            workflow_status: Current workflow status
            current_agent: Currently executing agent
            progress_data: Additional progress information
            
        Returns:
            True if update successful, False otherwise
        """
        
        try:
            if self.db_manager and DATABASE_AVAILABLE:
                await self.db_manager.update_task_status(
                    task_id=task_id,
                    workflow_status=workflow_status,
                    current_agent=current_agent,
                    additional_updates=progress_data
                )
                
                self.logger.debug(f"✅ Updated task {task_id} status to {workflow_status}")
                return True
            else:
                self.logger.warning("⚠️ Database manager not available for progress update")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Task progress update failed: {str(e)}")
            return False
    
    def get_output_path(self, seq_no: int, agent: Optional[str] = None) -> Path:
        """
        Get output path for specific task and agent.
        
        Args:
            seq_no: Sequential task number
            agent: Optional specific agent directory
            
        Returns:
            Path to output directory
        """
        
        try:
            if OUTPUT_MANAGER_AVAILABLE:
                output_manager = OutputStructureManager(seq_no)
                
                if agent:
                    if agent == "agent1":
                        return output_manager.get_agent1_path()
                    elif agent == "agent2":
                        return output_manager.get_agent2_path()
                    elif agent == "agent3":
                        return output_manager.get_agent3_testing_path()
                    elif agent == "agent4":
                        return output_manager.get_agent4_path()
                
                return output_manager.base_path
            else:
                # Fallback path construction
                base_path = Path(f"./generated_code/{seq_no}")
                if agent:
                    return base_path / agent
                return base_path
                
        except Exception as e:
            self.logger.error(f"❌ Output path generation failed: {str(e)}")
            return Path(f"./generated_code/{seq_no}")

# Convenience function for getting task generator
def get_task_generator(database_manager: Optional['DatabaseManager'] = None) -> SequentialTaskGenerator:
    """Get task generator instance"""
    return SequentialTaskGenerator(database_manager)

if __name__ == "__main__":
    # Test task generator
    async def test_task_generator():
        print("🧪 Testing Sequential Task Generator...")
        
        # Test without database (development mode)
        generator = SequentialTaskGenerator()
        
        task_result = await generator.create_new_task(
            instruction="Test mobile automation task",
            platform="mobile",
            pdf_content=b"fake pdf content",
            screenshots=[b"fake screenshot 1", b"fake screenshot 2"]
        )
        
        print(f"✅ Task creation: {task_result['success']}")
        print(f"   Task ID: {task_result.get('task_id')}")
        print(f"   Seq No: {task_result.get('seq_no')}")
        print(f"   Storage: {task_result.get('storage_type')}")
        print(f"   Output dirs: {len(task_result.get('output_directories', {}))}")
        
        # Test output path generation
        if task_result['success']:
            seq_no = task_result['seq_no']
            
            base_path = generator.get_output_path(seq_no)
            agent1_path = generator.get_output_path(seq_no, "agent1")
            
            print(f"✅ Output paths:")
            print(f"   Base: {base_path}")
            print(f"   Agent1: {agent1_path}")
        
        print("🎉 Task Generator testing completed!")
    
    import asyncio
    asyncio.run(test_task_generator())