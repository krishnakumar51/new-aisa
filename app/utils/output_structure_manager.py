"""
Output Structure Manager - AISA Framework
Manages the complete file organization and output structure for tasks
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Union

logger = logging.getLogger(__name__)

class OutputStructureManager:
    """
    Output structure manager for organizing task outputs.
    
    Creates and manages the directory structure:
    generated_code/{seq_no}/
    ├── agent1/                    # Blueprint & UI analysis
    ├── agent2/                    # Code generation & configuration  
    ├── agent3/testing/            # Testing & execution environment
    ├── agent4/                    # Final reports & analysis
    ├── conversation.json          # Agent communication log
    ├── workflow_summary.json      # Complete workflow metadata
    └── task_export.sqlite        # Task-specific database export
    """
    
    def __init__(self, seq_no: int, base_output_path: str = "./generated_code"):
        self.seq_no = seq_no
        self.base_output_path = Path(base_output_path)
        self.base_path = self.base_output_path / str(seq_no)
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
    def create_complete_structure(self) -> Dict[str, str]:
        """
        Create complete directory structure for the task.
        
        Returns:
            Dictionary mapping directory types to their paths
        """
        
        self.logger.info(f"📁 Creating output structure for task {self.seq_no}")
        
        try:
            directories = {}
            
            # Create base task directory
            self.base_path.mkdir(parents=True, exist_ok=True)
            directories["base"] = str(self.base_path)
            
            # Agent 1: Document analysis and blueprint
            agent1_path = self.base_path / "agent1"
            agent1_path.mkdir(exist_ok=True)
            directories["agent1"] = str(agent1_path)
            
            # Agent 2: Code generation and configuration
            agent2_path = self.base_path / "agent2"
            agent2_path.mkdir(exist_ok=True)
            
            # OCR templates subdirectory for Agent 2
            ocr_templates_path = agent2_path / "ocr_templates"
            ocr_templates_path.mkdir(exist_ok=True)
            
            directories["agent2"] = str(agent2_path)
            directories["ocr_templates"] = str(ocr_templates_path)
            
            # Agent 3: Testing and execution environment
            agent3_path = self.base_path / "agent3"
            agent3_testing_path = agent3_path / "testing"
            agent3_testing_path.mkdir(parents=True, exist_ok=True)
            
            # Testing subdirectories
            (agent3_testing_path / "venv").mkdir(exist_ok=True)
            (agent3_testing_path / "screenshots").mkdir(exist_ok=True)
            
            directories["agent3"] = str(agent3_path)
            directories["agent3_testing"] = str(agent3_testing_path)
            directories["agent3_venv"] = str(agent3_testing_path / "venv")
            directories["agent3_screenshots"] = str(agent3_testing_path / "screenshots")
            
            # Agent 4: Final reports and analysis
            agent4_path = self.base_path / "agent4"
            agent4_path.mkdir(exist_ok=True)
            directories["agent4"] = str(agent4_path)
            
            self.logger.info(f"✅ Created {len(directories)} directories for task {self.seq_no}")
            return directories
            
        except Exception as e:
            self.logger.error(f"❌ Directory structure creation failed: {str(e)}")
            return {}
    
    def get_agent1_path(self) -> Path:
        """Get Agent 1 output directory path"""
        return self.base_path / "agent1"
    
    def get_agent2_path(self) -> Path:
        """Get Agent 2 output directory path"""
        return self.base_path / "agent2"
    
    def get_agent3_path(self) -> Path:
        """Get Agent 3 output directory path"""
        return self.base_path / "agent3"
    
    def get_agent3_testing_path(self) -> Path:
        """Get Agent 3 testing environment path"""
        return self.base_path / "agent3" / "testing"
    
    def get_agent4_path(self) -> Path:
        """Get Agent 4 output directory path"""
        return self.base_path / "agent4"
    
    def save_agent1_blueprint(self, blueprint_data: Dict[str, Any]) -> str:
        """Save Agent 1 blueprint data"""
        
        try:
            agent1_path = self.get_agent1_path()
            blueprint_file = agent1_path / "blueprint.json"
            
            with open(blueprint_file, 'w', encoding='utf-8') as f:
                json.dump(blueprint_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"✅ Saved blueprint: {blueprint_file}")
            return str(blueprint_file)
            
        except Exception as e:
            self.logger.error(f"❌ Blueprint save failed: {str(e)}")
            raise
    
    def save_ui_elements(self, ui_elements: List[Dict[str, Any]]) -> str:
        """Save UI elements data for Agent 1"""
        
        try:
            agent1_path = self.get_agent1_path()
            ui_file = agent1_path / "ui_elements.json"
            
            with open(ui_file, 'w', encoding='utf-8') as f:
                json.dump(ui_elements, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"✅ Saved UI elements: {ui_file}")
            return str(ui_file)
            
        except Exception as e:
            self.logger.error(f"❌ UI elements save failed: {str(e)}")
            raise
    
    def save_ocr_analysis(self, ocr_data: Dict[str, Any]) -> str:
        """Save OCR analysis data for Agent 1"""
        
        try:
            agent1_path = self.get_agent1_path()
            ocr_file = agent1_path / "ocr_analysis.json"
            
            with open(ocr_file, 'w', encoding='utf-8') as f:
                json.dump(ocr_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"✅ Saved OCR analysis: {ocr_file}")
            return str(ocr_file)
            
        except Exception as e:
            self.logger.error(f"❌ OCR analysis save failed: {str(e)}")
            raise
    
    def save_automation_script(self, script_content: str, platform: str) -> str:
        """Save generated automation script for Agent 2"""
        
        try:
            agent2_path = self.get_agent2_path()
            script_file = agent2_path / f"automation_script_{platform}.py"
            
            with open(script_file, 'w', encoding='utf-8') as f:
                f.write(script_content)
            
            self.logger.info(f"✅ Saved automation script: {script_file}")
            return str(script_file)
            
        except Exception as e:
            self.logger.error(f"❌ Automation script save failed: {str(e)}")
            raise
    
    def save_requirements(self, requirements: List[str]) -> str:
        """Save requirements.txt for Agent 2"""
        
        try:
            agent2_path = self.get_agent2_path()
            req_file = agent2_path / "requirements.txt"
            
            with open(req_file, 'w', encoding='utf-8') as f:
                for req in requirements:
                    f.write(f"{req}\n")
            
            self.logger.info(f"✅ Saved requirements: {req_file}")
            return str(req_file)
            
        except Exception as e:
            self.logger.error(f"❌ Requirements save failed: {str(e)}")
            raise
    
    def save_driver_config(self, config_data: Dict[str, Any]) -> str:
        """Save driver configuration for Agent 2"""
        
        try:
            agent2_path = self.get_agent2_path()
            config_file = agent2_path / "config.json"
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"✅ Saved driver config: {config_file}")
            return str(config_file)
            
        except Exception as e:
            self.logger.error(f"❌ Driver config save failed: {str(e)}")
            raise
    
    def create_ocr_templates(self, ui_elements: List[Dict[str, Any]]) -> str:
        """Create OCR validation templates for Agent 2"""
        
        try:
            agent2_path = self.get_agent2_path()
            templates_path = agent2_path / "ocr_templates"
            templates_path.mkdir(exist_ok=True)
            
            # Create template for each UI element
            for i, element in enumerate(ui_elements):
                template_file = templates_path / f"element_{i+1}_template.json"
                template_data = {
                    "element_id": i + 1,
                    "element_type": element.get("element_type", "unknown"),
                    "text_content": element.get("text", ""),
                    "selector": element.get("selector", ""),
                    "coordinates": element.get("coordinates", {}),
                    "confidence_threshold": 0.8,
                    "validation_enabled": True
                }
                
                with open(template_file, 'w', encoding='utf-8') as f:
                    json.dump(template_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"✅ Created {len(ui_elements)} OCR templates")
            return str(templates_path)
            
        except Exception as e:
            self.logger.error(f"❌ OCR templates creation failed: {str(e)}")
            raise
    
    def save_execution_logs(self, execution_results: Dict[str, Any]) -> str:
        """Save execution logs for Agent 3"""
        
        try:
            agent3_testing_path = self.get_agent3_testing_path()
            logs_file = agent3_testing_path / "execution_logs.json"
            
            with open(logs_file, 'w', encoding='utf-8') as f:
                json.dump(execution_results, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"✅ Saved execution logs: {logs_file}")
            return str(logs_file)
            
        except Exception as e:
            self.logger.error(f"❌ Execution logs save failed: {str(e)}")
            raise
    
    def save_test_results(self, test_results: Dict[str, Any]) -> str:
        """Save test results for Agent 3"""
        
        try:
            agent3_testing_path = self.get_agent3_testing_path()
            results_file = agent3_testing_path / "test_results.json"
            
            with open(results_file, 'w', encoding='utf-8') as f:
                json.dump(test_results, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"✅ Saved test results: {results_file}")
            return str(results_file)
            
        except Exception as e:
            self.logger.error(f"❌ Test results save failed: {str(e)}")
            raise
    
    def save_final_report(self, report_content: str) -> str:
        """Save final markdown report for Agent 4"""
        
        try:
            agent4_path = self.get_agent4_path()
            report_file = agent4_path / "final_report.md"
            
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report_content)
            
            self.logger.info(f"✅ Saved final report: {report_file}")
            return str(report_file)
            
        except Exception as e:
            self.logger.error(f"❌ Final report save failed: {str(e)}")
            raise
    
    def save_confidence_analysis(self, analysis_data: Dict[str, Any]) -> str:
        """Save confidence analysis for Agent 4"""
        
        try:
            agent4_path = self.get_agent4_path()
            analysis_file = agent4_path / "confidence_analysis.json"
            
            with open(analysis_file, 'w', encoding='utf-8') as f:
                json.dump(analysis_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"✅ Saved confidence analysis: {analysis_file}")
            return str(analysis_file)
            
        except Exception as e:
            self.logger.error(f"❌ Confidence analysis save failed: {str(e)}")
            raise
    
    def save_html_dashboard(self, html_content: str) -> str:
        """Save HTML performance dashboard for Agent 4"""
        
        try:
            agent4_path = self.get_agent4_path()
            dashboard_file = agent4_path / "performance_dashboard.html"
            
            with open(dashboard_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            self.logger.info(f"✅ Saved HTML dashboard: {dashboard_file}")
            return str(dashboard_file)
            
        except Exception as e:
            self.logger.error(f"❌ HTML dashboard save failed: {str(e)}")
            raise
    
    def save_csv_data(self, csv_data: List[Dict[str, Any]]) -> str:
        """Save CSV data export for Agent 4"""
        
        try:
            agent4_path = self.get_agent4_path()
            csv_file = agent4_path / "task_data.csv"
            
            if csv_data:
                import csv
                fieldnames = csv_data[0].keys()
                
                with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(csv_data)
            
            self.logger.info(f"✅ Saved CSV data: {csv_file}")
            return str(csv_file)
            
        except Exception as e:
            self.logger.error(f"❌ CSV data save failed: {str(e)}")
            raise
    
    def save_conversation_log(self, conversation_data: Dict[str, Any]) -> str:
        """Save complete conversation log"""
        
        try:
            conv_file = self.base_path / "conversation.json"
            
            with open(conv_file, 'w', encoding='utf-8') as f:
                json.dump(conversation_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"✅ Saved conversation log: {conv_file}")
            return str(conv_file)
            
        except Exception as e:
            self.logger.error(f"❌ Conversation log save failed: {str(e)}")
            raise
    
    def save_workflow_summary(self, summary_data: Dict[str, Any]) -> str:
        """Save complete workflow summary"""
        
        try:
            summary_file = self.base_path / "workflow_summary.json"
            
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(summary_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"✅ Saved workflow summary: {summary_file}")
            return str(summary_file)
            
        except Exception as e:
            self.logger.error(f"❌ Workflow summary save failed: {str(e)}")
            raise
    
    def check_output_files(self) -> Dict[str, Any]:
        """Check which output files exist for the task"""
        
        try:
            files_status = {}
            
            # Check main directories
            agents = ["agent1", "agent2", "agent3", "agent4"]
            for agent in agents:
                agent_path = self.base_path / agent
                files_status[f"{agent}_directory"] = agent_path.exists()
            
            # Check key files
            key_files = [
                ("blueprint", "agent1/blueprint.json"),
                ("automation_script", "agent2/automation_script_*.py"),
                ("test_results", "agent3/testing/test_results.json"),
                ("final_report", "agent4/final_report.md"),
                ("conversation_log", "conversation.json"),
                ("workflow_summary", "workflow_summary.json")
            ]
            
            for file_key, file_pattern in key_files:
                file_path = self.base_path / file_pattern.replace("*", "web")  # Check web variant
                files_status[file_key] = file_path.exists()
            
            return {
                "task_seq_no": self.seq_no,
                "base_path": str(self.base_path),
                "files_status": files_status,
                "checked_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"❌ Output file check failed: {str(e)}")
            return {"error": str(e)}
    
    def get_file_paths(self) -> Dict[str, str]:
        """Get all expected file paths for the task"""
        
        return {
            "blueprint": str(self.get_agent1_path() / "blueprint.json"),
            "ui_elements": str(self.get_agent1_path() / "ui_elements.json"),
            "ocr_analysis": str(self.get_agent1_path() / "ocr_analysis.json"),
            "automation_script": str(self.get_agent2_path() / "automation_script.py"),
            "requirements": str(self.get_agent2_path() / "requirements.txt"),
            "config": str(self.get_agent2_path() / "config.json"),
            "execution_logs": str(self.get_agent3_testing_path() / "execution_logs.json"),
            "test_results": str(self.get_agent3_testing_path() / "test_results.json"),
            "final_report": str(self.get_agent4_path() / "final_report.md"),
            "confidence_analysis": str(self.get_agent4_path() / "confidence_analysis.json"),
            "dashboard": str(self.get_agent4_path() / "performance_dashboard.html"),
            "conversation": str(self.base_path / "conversation.json"),
            "workflow_summary": str(self.base_path / "workflow_summary.json")
        }

if __name__ == "__main__":
    # Test output structure manager
    print("🧪 Testing Output Structure Manager...")
    
    # Create test structure
    manager = OutputStructureManager(9999)
    directories = manager.create_complete_structure()
    
    print(f"✅ Created directories: {len(directories)}")
    for dir_type, dir_path in directories.items():
        print(f"   {dir_type}: {dir_path}")
    
    # Test file operations
    test_blueprint = {
        "task_id": 9999,
        "platform": "mobile",
        "ui_elements": [{"type": "button", "text": "Login"}],
        "workflow_steps": [{"step": 1, "action": "click", "target": "login"}]
    }
    
    blueprint_path = manager.save_agent1_blueprint(test_blueprint)
    print(f"✅ Saved test blueprint: {blueprint_path}")
    
    # Check output files
    file_status = manager.check_output_files()
    print(f"✅ File status check: {file_status['files_status']['blueprint']}")
    
    print("🎉 Output Structure Manager testing completed!")