"""
Database Manager - AISA Framework - COMPLETE FIX
CRITICAL ISSUES FIXED:
1. Added missing log_supervisor_decision method
2. Maintained all existing functionality and methods
"""

import asyncio
import aiosqlite
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)

class DatabaseManager:
    """
    Enhanced database manager for AISA framework with comprehensive tracking.
    
    Features:
    - Sequential task management with seq_no
    - LangGraph tool execution logging
    - Agent communication tracking
    - Output file management
    - State persistence support
    """
    
    def __init__(self, db_path: str = "./runtime/databases/main.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self._connection_pool: Dict[str, aiosqlite.Connection] = {}

    async def initialize_database(self) -> Dict[str, Any]:
        """Initialize database with all required tables"""
        try:
            self.logger.info("🗄️ Initializing AISA database...")
            
            async with aiosqlite.connect(self.db_path) as db:
                # Enable foreign keys
                await db.execute("PRAGMA foreign_keys = ON")
                
                # Create core tables
                await self._create_core_tables(db)
                await self._create_langgraph_tables(db)
                await self._create_collaboration_tables(db)
                
                await db.commit()
                
            self.logger.info("✅ Database initialized successfully")
            
            return {
                "success": True,
                "database_path": str(self.db_path),
                "tables_created": [
                    "automation_tasks", "workflow_steps", "langgraph_tool_executions",
                    "agent_communications", "generated_files", "supervisor_decisions"
                ],
                "initialized_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"❌ Database initialization failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "database_path": str(self.db_path)
            }

    async def _create_core_tables(self, db: aiosqlite.Connection) -> None:
        """Create core automation tables"""
        # Main automation tasks table with sequential numbering
        await db.execute("""
            CREATE TABLE IF NOT EXISTS automation_tasks (
                task_id INTEGER PRIMARY KEY AUTOINCREMENT,
                seq_no INTEGER UNIQUE NOT NULL,
                instruction TEXT NOT NULL,
                platform TEXT CHECK(platform IN ('web', 'mobile', 'auto-detect')) NOT NULL,
                pdf_content BLOB,
                screenshots JSON,
                workflow_status TEXT DEFAULT 'initiated',
                current_agent TEXT,
                retry_count INTEGER DEFAULT 0,
                review JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                started_at TIMESTAMP,
                completed_at TIMESTAMP,
                thread_id TEXT,
                checkpoint_id TEXT
            )
        """)
        
        # Workflow steps tracking
        await db.execute("""
            CREATE TABLE IF NOT EXISTS workflow_steps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                agent_name TEXT NOT NULL,
                step_number INTEGER NOT NULL,
                step_description TEXT,
                status TEXT CHECK(status IN ('pending', 'in_progress', 'completed', 'failed')) DEFAULT 'pending',
                ocr_data JSON,
                screenshot_path TEXT,
                execution_time REAL,
                error_details TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES automation_tasks (task_id)
            )
        """)
        
        # Generated files tracking
        await db.execute("""
            CREATE TABLE IF NOT EXISTS generated_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                agent_name TEXT NOT NULL,
                filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_type TEXT,
                file_size INTEGER,
                content_preview TEXT,
                saved_by TEXT,
                blueprint_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES automation_tasks (task_id)
            )
        """)

    async def _create_langgraph_tables(self, db: aiosqlite.Connection) -> None:
        """Create LangGraph specific tables"""
        # Tool execution logging
        await db.execute("""
            CREATE TABLE IF NOT EXISTS langgraph_tool_executions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                agent_name TEXT NOT NULL,
                tool_name TEXT NOT NULL,
                tool_input JSON NOT NULL,
                tool_output JSON,
                execution_status TEXT CHECK(execution_status IN ('running', 'success', 'failed')),
                execution_time REAL,
                error_message TEXT,
                review_data JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES automation_tasks (task_id)
            )
        """)
        
        # State snapshots for recovery
        await db.execute("""
            CREATE TABLE IF NOT EXISTS langgraph_state_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                checkpoint_id TEXT NOT NULL,
                thread_id TEXT NOT NULL,
                current_node TEXT,
                complete_state_json JSON NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES automation_tasks (task_id)
            )
        """)

    async def _create_collaboration_tables(self, db: aiosqlite.Connection) -> None:
        """Create agent collaboration tables"""
        # Agent communications
        await db.execute("""
            CREATE TABLE IF NOT EXISTS agent_communications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                from_agent TEXT NOT NULL,
                to_agent TEXT NOT NULL,
                message_type TEXT CHECK(message_type IN ('collaboration_request', 'fix_response', 'status_update')),
                message_content JSON NOT NULL,
                langgraph_message_id TEXT,
                thread_id TEXT,
                checkpoint_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES automation_tasks (task_id)
            )
        """)
        
        # Supervisor decisions
        await db.execute("""
            CREATE TABLE IF NOT EXISTS supervisor_decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                decision_type TEXT CHECK(decision_type IN ('route', 'collaboration', 'retry', 'complete')),
                from_agent TEXT,
                to_agent TEXT,
                reasoning TEXT NOT NULL,
                confidence REAL,
                additional_data JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES automation_tasks (task_id)
            )
        """)

    async def create_task_with_langgraph(
        self,
        instruction: str,
        platform: str,
        additional_data: Dict[str, Any],
        thread_id: Optional[str] = None,
        checkpoint_id: Optional[str] = None
    ) -> int:
        """Create new automation task with LangGraph integration"""
        try:
            # Generate sequential number
            seq_no = await self._get_next_sequence_number()
            
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute("""
                    INSERT INTO automation_tasks
                    (seq_no, instruction, platform, pdf_content, screenshots, thread_id, checkpoint_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    seq_no, instruction, platform,
                    additional_data.get("pdf_content"),
                    json.dumps(additional_data.get("screenshots", [])),
                    thread_id, checkpoint_id
                ))
                
                task_id = cursor.lastrowid
                await db.commit()
                
            self.logger.info(f"✅ Created task {task_id} with seq_no {seq_no}")
            return task_id
            
        except Exception as e:
            self.logger.error(f"❌ Task creation failed: {str(e)}")
            raise

    async def _get_next_sequence_number(self) -> int:
        """Get next sequential task number"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT MAX(seq_no) FROM automation_tasks") as cursor:
                row = await cursor.fetchone()
                return (row[0] or 0) + 1

    async def log_tool_execution(
        self,
        task_id: int,
        agent_name: str,
        tool_name: str,
        tool_input: Dict[str, Any],
        execution_status: str = "running"
    ) -> int:
        """Log tool execution start"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute("""
                    INSERT INTO langgraph_tool_executions
                    (task_id, agent_name, tool_name, tool_input, execution_status)
                    VALUES (?, ?, ?, ?, ?)
                """, (task_id, agent_name, tool_name, json.dumps(tool_input), execution_status))
                
                execution_id = cursor.lastrowid
                await db.commit()
                
            return execution_id
            
        except Exception as e:
            self.logger.error(f"❌ Tool execution logging failed: {str(e)}")
            raise

    async def update_tool_execution(
        self,
        execution_id: int,
        tool_output: Optional[Dict[str, Any]],
        execution_status: str,
        execution_time: float,
        error_message: str = "",
        review_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """Update tool execution with results"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    UPDATE langgraph_tool_executions
                    SET tool_output = ?, execution_status = ?, execution_time = ?,
                        error_message = ?, review_data = ?
                    WHERE id = ?
                """, (
                    json.dumps(tool_output) if tool_output else None,
                    execution_status, execution_time, error_message,
                    json.dumps(review_data) if review_data else None,
                    execution_id
                ))
                
                await db.commit()
                
        except Exception as e:
            self.logger.error(f"❌ Tool execution update failed: {str(e)}")
            raise

    # CRITICAL FIX: This method was COMPLETELY MISSING - causing the main error
    async def log_supervisor_decision(
        self,
        task_id: int,
        decision_type: str,
        reasoning: str,
        confidence: float,
        from_agent: Optional[str] = None,
        to_agent: Optional[str] = None,
        additional_data: Optional[Dict[str, Any]] = None
    ) -> int:
        """Log supervisor routing decision - CRITICAL FIX: This method was missing"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute("""
                    INSERT INTO supervisor_decisions
                    (task_id, decision_type, from_agent, to_agent, reasoning, confidence, additional_data)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    task_id, decision_type, from_agent, to_agent, reasoning, confidence,
                    json.dumps(additional_data) if additional_data else None
                ))
                
                decision_id = cursor.lastrowid
                await db.commit()
                
            self.logger.info(f"✅ Supervisor decision logged: {decision_id}")
            return decision_id
            
        except Exception as e:
            self.logger.error(f"❌ Supervisor decision logging failed: {str(e)}")
            raise

    async def log_agent_message(
        self,
        task_id: int,
        from_agent: str,
        to_agent: str,
        message_type: str,
        message_content: Dict[str, Any],
        langgraph_message_id: Optional[str] = None,
        thread_id: Optional[str] = None,
        checkpoint_id: Optional[str] = None
    ) -> int:
        """Log agent-to-agent communication"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute("""
                    INSERT INTO agent_communications
                    (task_id, from_agent, to_agent, message_type, message_content,
                     langgraph_message_id, thread_id, checkpoint_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    task_id, from_agent, to_agent, message_type,
                    json.dumps(message_content), langgraph_message_id,
                    thread_id, checkpoint_id
                ))
                
                message_id = cursor.lastrowid
                await db.commit()
                
            return message_id
            
        except Exception as e:
            self.logger.error(f"❌ Agent message logging failed: {str(e)}")
            raise

    async def log_output_file(
        self,
        task_id: int,
        agent_name: str,
        filename: str,
        file_path: str,
        file_type: str,
        file_size: int,
        content_preview: str = "",
        saved_by: str = "",
        blueprint_id: Optional[str] = None
    ) -> int:
        """Log generated output file"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute("""
                    INSERT INTO generated_files
                    (task_id, agent_name, filename, file_path, file_type,
                     file_size, content_preview, saved_by, blueprint_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    task_id, agent_name, filename, file_path, file_type,
                    file_size, content_preview, saved_by, blueprint_id
                ))
                
                file_id = cursor.lastrowid
                await db.commit()
                
            return file_id
            
        except Exception as e:
            self.logger.error(f"❌ Output file logging failed: {str(e)}")
            raise

    async def get_task_by_seq_no(self, seq_no: int) -> Optional[Dict[str, Any]]:
        """Get task information by sequential number"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute("""
                    SELECT * FROM automation_tasks WHERE seq_no = ?
                """, (seq_no,)) as cursor:
                    row = await cursor.fetchone()
                    if row:
                        return dict(row)
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Task retrieval failed: {str(e)}")
            return None

    async def update_task_status(
        self,
        task_id: int,
        workflow_status: str,
        current_agent: Optional[str] = None,
        additional_updates: Optional[Dict[str, Any]] = None
    ) -> None:
        """Update task status and current agent"""
        try:
            updates = {"workflow_status": workflow_status}
            if current_agent:
                updates["current_agent"] = current_agent
            if additional_updates:
                updates.update(additional_updates)
                
            set_clauses = []
            values = []
            
            for key, value in updates.items():
                set_clauses.append(f"{key} = ?")
                values.append(value)
            
            values.append(task_id)
            
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(f"""
                    UPDATE automation_tasks
                    SET {', '.join(set_clauses)}, updated_at = CURRENT_TIMESTAMP
                    WHERE task_id = ?
                """, values)
                
                await db.commit()
                
        except Exception as e:
            self.logger.error(f"❌ Task status update failed: {str(e)}")
            raise

    async def get_workflow_steps_status(self, task_id: int) -> List[Dict[str, Any]]:
        """Get workflow steps status for task"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute("""
                    SELECT * FROM workflow_steps
                    WHERE task_id = ?
                    ORDER BY step_number
                """, (task_id,)) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
                    
        except Exception as e:
            self.logger.error(f"❌ Workflow steps retrieval failed: {str(e)}")
            return []

    async def get_agent_communications(self, task_id: int) -> List[Dict[str, Any]]:
        """Get agent communications for task"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute("""
                    SELECT * FROM agent_communications
                    WHERE task_id = ?
                    ORDER BY created_at
                """, (task_id,)) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
                    
        except Exception as e:
            self.logger.error(f"❌ Agent communications retrieval failed: {str(e)}")
            return []

    async def check_connection(self) -> bool:
        """Check database connection health"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("SELECT 1")
            return True
        except Exception as e:
            self.logger.error(f"❌ Database connection check failed: {str(e)}")
            return False

    async def close(self) -> None:
        """Close database connections"""
        try:
            for conn in self._connection_pool.values():
                await conn.close()
            self._connection_pool.clear()
            self.logger.info("✅ Database connections closed")
        except Exception as e:
            self.logger.error(f"❌ Database close failed: {str(e)}")

# Global database manager instance
_database_manager: Optional[DatabaseManager] = None

async def get_database_manager(db_path: str = "./runtime/databases/main.db") -> DatabaseManager:
    """Get global database manager instance"""
    global _database_manager
    
    if _database_manager is None:
        _database_manager = DatabaseManager(db_path)
        await _database_manager.initialize_database()
    
    return _database_manager