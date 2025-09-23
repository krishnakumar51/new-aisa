"""
Simple AISA Multi-Agent Framework Demo
Demonstrates the flow of agents using LangGraph orchestration with basic tool calls
"""

import json
import asyncio
from typing import Dict, Any, List, TypedDict, Annotated, Literal
from datetime import datetime
from pathlib import Path
import random
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.tools import tool
from langgraph.checkpoint.sqlite import SqliteSaver
import operator

# Create output directory
OUTPUT_DIR = Path("generated_code")
OUTPUT_DIR.mkdir(exist_ok=True)

# ============= STATE DEFINITION =============
class WorkflowState(TypedDict):
    """Main workflow state that flows through all agents"""
    task_id: str
    instruction: str
    platform: Literal["web", "mobile", "auto"]
    current_agent: str
    messages: Annotated[List[str], operator.add]
    
    # Agent outputs
    blueprint: Dict[str, Any]
    generated_code: Dict[str, Any]
    test_results: Dict[str, Any]
    final_report: Dict[str, Any]
    
    # Workflow metadata
    status: str
    error_count: int
    retry_count: int
    completion_percentage: int

# ============= TOOLS DEFINITION =============

@tool
def analyze_document_tool(instruction: str, platform: str) -> Dict[str, Any]:
    """Agent 1 Tool: Analyze instruction and create blueprint"""
    print(f"📄 [Tool] Analyzing document: {instruction[:50]}...")
    
    # Simulate document analysis
    blueprint = {
        "target_app": "Outlook" if "email" in instruction.lower() else "Generic App",
        "platform": platform,
        "complexity_score": random.randint(3, 8),
        "ui_elements": [
            {"type": "button", "id": "compose_btn", "text": "New Email"},
            {"type": "input", "id": "to_field", "placeholder": "To:"},
            {"type": "input", "id": "subject_field", "placeholder": "Subject:"},
            {"type": "textarea", "id": "body_field", "placeholder": "Message body"}
        ],
        "workflow_steps": [
            {"step": 1, "action": "click", "target": "compose_btn"},
            {"step": 2, "action": "type", "target": "to_field", "value": "recipient@example.com"},
            {"step": 3, "action": "type", "target": "subject_field", "value": "Automated Email"},
            {"step": 4, "action": "type", "target": "body_field", "value": "This is an automated message"},
            {"step": 5, "action": "click", "target": "send_btn"}
        ],
        "created_at": datetime.now().isoformat()
    }
    return blueprint

@tool
def generate_automation_code_tool(blueprint: Dict[str, Any]) -> Dict[str, Any]:
    """Agent 2 Tool: Generate automation code from blueprint"""
    print(f"🔧 [Tool] Generating {blueprint.get('platform', 'web')} automation code...")
    
    platform = blueprint.get("platform", "web")
    
    if platform == "web":
        code = '''from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class WebAutomation:
    def __init__(self):
        self.driver = webdriver.Chrome()
        
    def execute_workflow(self):
        self.driver.get("https://outlook.com")
        
        # Click compose button
        compose_btn = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.ID, "compose_btn"))
        )
        compose_btn.click()
        
        # Fill email fields
        self.driver.find_element(By.ID, "to_field").send_keys("recipient@example.com")
        self.driver.find_element(By.ID, "subject_field").send_keys("Automated Email")
        self.driver.find_element(By.ID, "body_field").send_keys("This is an automated message")
        
        # Send email
        self.driver.find_element(By.ID, "send_btn").click()

if __name__ == "__main__":
    automation = WebAutomation()
    automation.execute_workflow()
'''
    else:  # mobile
        code = '''from appium import webdriver
from appium.webdriver.common.mobileby import MobileBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class MobileAutomation:
    def __init__(self):
        caps = {
            "platformName": "Android",
            "platformVersion": "11.0",
            "deviceName": "emulator",
            "appPackage": "com.microsoft.office.outlook",
            "appActivity": ".MainActivity"
        }
        self.driver = webdriver.Remote("http://localhost:4723/wd/hub", caps)
        
    def execute_workflow(self):
        # Click compose button
        compose_btn = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((MobileBy.ID, "compose_btn"))
        )
        compose_btn.click()
        
        # Fill email fields
        self.driver.find_element(MobileBy.ID, "to_field").send_keys("recipient@example.com")
        self.driver.find_element(MobileBy.ID, "subject_field").send_keys("Automated Email")
        self.driver.find_element(MobileBy.ID, "body_field").send_keys("This is an automated message")
        
        # Send email
        self.driver.find_element(MobileBy.ID, "send_btn").click()

if __name__ == "__main__":
    automation = MobileAutomation()
    automation.execute_workflow()
'''
    
    requirements = "selenium==4.15.2\nwebdriver-manager==4.0.1" if platform == "web" else "Appium-Python-Client==2.11.1\nselenium==4.15.2"
    
    return {
        "platform": platform,
        "script": code,
        "requirements": requirements,
        "filename": f"automation_{platform}.py",
        "generated_at": datetime.now().isoformat()
    }

@tool
def test_automation_script_tool(code_data: Dict[str, Any]) -> Dict[str, Any]:
    """Agent 3 Tool: Test and validate the generated script"""
    print(f"🧪 [Tool] Testing {code_data.get('platform')} automation script...")
    
    # Simulate testing
    test_results = {
        "syntax_valid": True,
        "imports_available": random.choice([True, False]),
        "environment_ready": True,
        "mock_execution": "success" if random.random() > 0.3 else "failed",
        "errors": [],
        "warnings": ["WebDriver not installed"] if random.random() > 0.7 else [],
        "tested_at": datetime.now().isoformat()
    }
    
    if test_results["mock_execution"] == "failed":
        test_results["errors"].append("Element 'send_btn' not found - may need alternative selector")
    
    return test_results

@tool
def generate_final_report_tool(blueprint: Dict, code: Dict, test_results: Dict) -> Dict[str, Any]:
    """Agent 4 Tool: Generate comprehensive final report"""
    print("📊 [Tool] Generating final automation report...")
    
    success_score = 0
    if blueprint: success_score += 25
    if code: success_score += 25
    if test_results.get("syntax_valid"): success_score += 25
    if test_results.get("mock_execution") == "success": success_score += 25
    
    report = {
        "summary": {
            "task_completed": success_score >= 75,
            "success_score": success_score,
            "confidence_level": f"{success_score}%",
            "platform": blueprint.get("platform", "unknown"),
            "complexity": blueprint.get("complexity_score", 0)
        },
        "agent_outputs": {
            "agent1_blueprint": "✅ Generated" if blueprint else "❌ Failed",
            "agent2_code": "✅ Generated" if code else "❌ Failed",
            "agent3_testing": "✅ Passed" if test_results.get("mock_execution") == "success" else "⚠️ Issues Found",
            "agent4_report": "✅ Complete"
        },
        "recommendations": [],
        "generated_files": [
            f"blueprint.json",
            code.get("filename", "automation.py"),
            "requirements.txt",
            "test_results.json",
            "final_report.json"
        ],
        "report_generated_at": datetime.now().isoformat()
    }
    
    if test_results.get("errors"):
        report["recommendations"].append("Fix selector issues identified during testing")
    if not test_results.get("imports_available"):
        report["recommendations"].append("Install required dependencies from requirements.txt")
        
    return report

@tool
def supervisor_decision_tool(state: Dict[str, Any]) -> str:
    """Supervisor Tool: Make routing decisions based on workflow state"""
    print(f"🎯 [Supervisor Tool] Analyzing workflow state for routing decision...")
    
    current = state.get("current_agent", "")
    errors = state.get("error_count", 0)
    
    # Routing logic
    if errors > 3:
        return "end"
    
    if current == "agent1" and state.get("blueprint"):
        return "agent2"
    elif current == "agent2" and state.get("generated_code"):
        return "agent3"
    elif current == "agent3":
        # Check if we need collaboration (retry with Agent2)
        if state.get("test_results", {}).get("mock_execution") == "failed" and state.get("retry_count", 0) < 2:
            print("   ↩️ Test failed, requesting collaboration with Agent2 for fixes")
            return "agent2"  # Go back to agent2 for fixes
        return "agent4"
    elif current == "agent4":
        return "end"
    
    return "end"

# ============= AGENT IMPLEMENTATIONS =============

async def agent1_blueprint(state: WorkflowState) -> Dict[str, Any]:
    """Agent 1: Analyze document and create blueprint"""
    print("\n🔵 [Agent 1] Starting Blueprint Generation...")
    
    # Use tool to analyze document
    blueprint = analyze_document_tool.invoke({
        "instruction": state["instruction"],
        "platform": state["platform"]
    })
    
    # Save blueprint to file
    task_dir = OUTPUT_DIR / state["task_id"] / "agent1"
    task_dir.mkdir(parents=True, exist_ok=True)
    
    with open(task_dir / "blueprint.json", "w") as f:
        json.dump(blueprint, f, indent=2)
    
    print(f"   ✅ Blueprint created with {len(blueprint['workflow_steps'])} steps")
    
    return {
        "blueprint": blueprint,
        "current_agent": "agent1",
        "messages": [f"Agent1: Blueprint generated with complexity score {blueprint['complexity_score']}"],
        "completion_percentage": 25
    }

async def agent2_code_generation(state: WorkflowState) -> Dict[str, Any]:
    """Agent 2: Generate automation code from blueprint"""
    print("\n🔧 [Agent 2] Starting Code Generation...")
    
    # Check if this is a retry from Agent3
    if state.get("retry_count", 0) > 0:
        print("   🔄 Applying fixes based on Agent3 feedback...")
    
    # Use tool to generate code
    code_data = generate_automation_code_tool.invoke({"blueprint": state["blueprint"]})
    
    # Save generated code
    task_dir = OUTPUT_DIR / state["task_id"] / "agent2"
    task_dir.mkdir(parents=True, exist_ok=True)
    
    with open(task_dir / code_data["filename"], "w") as f:
        f.write(code_data["script"])
    
    with open(task_dir / "requirements.txt", "w") as f:
        f.write(code_data["requirements"])
    
    print(f"   ✅ Generated {code_data['platform']} automation script")
    
    retry_count = state.get("retry_count", 0)
    if retry_count > 0:
        retry_count += 1
    
    return {
        "generated_code": code_data,
        "current_agent": "agent2",
        "messages": [f"Agent2: Code generated for {code_data['platform']} platform"],
        "completion_percentage": 50,
        "retry_count": retry_count
    }

async def agent3_testing(state: WorkflowState) -> Dict[str, Any]:
    """Agent 3: Test and validate the generated code"""
    print("\n🧪 [Agent 3] Starting Testing & Validation...")
    
    # Use tool to test the code
    test_results = test_automation_script_tool.invoke({"code_data": state["generated_code"]})
    
    # Save test results
    task_dir = OUTPUT_DIR / state["task_id"] / "agent3"
    task_dir.mkdir(parents=True, exist_ok=True)
    
    with open(task_dir / "test_results.json", "w") as f:
        json.dump(test_results, f, indent=2)
    
    status_icon = "✅" if test_results["mock_execution"] == "success" else "⚠️"
    print(f"   {status_icon} Test execution: {test_results['mock_execution']}")
    
    if test_results.get("errors"):
        print(f"   ⚠️ Errors found: {test_results['errors']}")
    
    error_count = state.get("error_count", 0)
    if test_results["mock_execution"] == "failed":
        error_count += 1
    
    return {
        "test_results": test_results,
        "current_agent": "agent3",
        "messages": [f"Agent3: Testing completed - {test_results['mock_execution']}"],
        "completion_percentage": 75,
        "error_count": error_count
    }

async def agent4_reporting(state: WorkflowState) -> Dict[str, Any]:
    """Agent 4: Generate final comprehensive report"""
    print("\n📊 [Agent 4] Generating Final Report...")
    
    # Use tool to generate report
    report = generate_final_report_tool.invoke({
        "blueprint": state.get("blueprint", {}),
        "code": state.get("generated_code", {}),
        "test_results": state.get("test_results", {})
    })
    
    # Save final report
    task_dir = OUTPUT_DIR / state["task_id"] / "agent4"
    task_dir.mkdir(parents=True, exist_ok=True)
    
    with open(task_dir / "final_report.json", "w") as f:
        json.dump(report, f, indent=2)
    
    # Create workflow summary
    summary = {
        "task_id": state["task_id"],
        "instruction": state["instruction"],
        "platform": state["platform"],
        "success": report["summary"]["task_completed"],
        "confidence": report["summary"]["confidence_level"],
        "messages": state.get("messages", []),
        "generated_files": report["generated_files"]
    }
    
    with open(OUTPUT_DIR / state["task_id"] / "workflow_summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    
    print(f"   ✅ Report generated with {report['summary']['success_score']}% success score")
    
    return {
        "final_report": report,
        "current_agent": "agent4",
        "messages": [f"Agent4: Final report generated - Success: {report['summary']['task_completed']}"],
        "completion_percentage": 100,
        "status": "completed"
    }

async def supervisor(state: WorkflowState) -> Dict[str, Any]:
    """Supervisor: Coordinate agent workflow and make routing decisions"""
    print("\n🎯 [Supervisor] Making routing decision...")
    
    decision = supervisor_decision_tool.invoke({"state": dict(state)})
    
    print(f"   → Routing to: {decision}")
    
    return {
        "current_agent": "supervisor",
        "messages": [f"Supervisor: Routing to {decision}"],
        "next": decision
    }

# ============= ROUTING FUNCTIONS =============

def route_supervisor(state: WorkflowState) -> str:
    """Route from supervisor based on decision"""
    next_agent = state.get("next", "end")
    
    if next_agent == "end":
        return END
    
    return next_agent

# ============= WORKFLOW SETUP =============

def create_workflow() -> StateGraph:
    """Create the LangGraph workflow with all agents"""
    
    # Create the workflow graph
    workflow = StateGraph(WorkflowState)
    
    # Add nodes for each agent
    workflow.add_node("agent1", agent1_blueprint)
    workflow.add_node("agent2", agent2_code_generation)
    workflow.add_node("agent3", agent3_testing)
    workflow.add_node("agent4", agent4_reporting)
    workflow.add_node("supervisor", supervisor)
    
    # Set entry point
    workflow.set_entry_point("agent1")
    
    # Add edges
    workflow.add_edge("agent1", "supervisor")
    workflow.add_edge("agent2", "supervisor")
    workflow.add_edge("agent3", "supervisor")
    workflow.add_edge("agent4", END)
    
    # Add conditional edges from supervisor
    workflow.add_conditional_edges(
        "supervisor",
        route_supervisor,
        {
            "agent2": "agent2",
            "agent3": "agent3",
            "agent4": "agent4",
            END: END
        }
    )
    
    return workflow

# ============= MAIN EXECUTION =============

async def run_automation_workflow(instruction: str, platform: str = "web"):
    """Execute the complete automation workflow"""
    
    print("\n" + "="*60)
    print("🚀 AISA MULTI-AGENT AUTOMATION FRAMEWORK")
    print("="*60)
    
    # Generate task ID
    task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    print(f"\n📋 Task Details:")
    print(f"   • Task ID: {task_id}")
    print(f"   • Instruction: {instruction}")
    print(f"   • Platform: {platform}")
    print(f"   • Output Directory: {OUTPUT_DIR / task_id}")
    
    # Initial state
    initial_state = WorkflowState(
        task_id=task_id,
        instruction=instruction,
        platform=platform,
        current_agent="start",
        messages=[],
        blueprint={},
        generated_code={},
        test_results={},
        final_report={},
        status="started",
        error_count=0,
        retry_count=0,
        completion_percentage=0
    )
    
    # Create workflow
    workflow = create_workflow()
    
    # Setup checkpointing (optional - for state persistence)
    checkpointer = SqliteSaver.from_conn_string(":memory:")  # Use in-memory for demo
    
    # Compile the workflow
    app = workflow.compile(checkpointer=checkpointer)
    
    # Execute workflow
    print("\n" + "-"*60)
    print("🔄 STARTING WORKFLOW EXECUTION")
    print("-"*60)
    
    try:
        # Run the workflow
        config = {"configurable": {"thread_id": task_id}}
        final_state = await app.ainvoke(initial_state, config)
        
        print("\n" + "="*60)
        print("✅ WORKFLOW COMPLETED SUCCESSFULLY!")
        print("="*60)
        
        print(f"\n📊 Final Results:")
        if final_state.get("final_report"):
            report = final_state["final_report"]["summary"]
            print(f"   • Success Score: {report['success_score']}%")
            print(f"   • Confidence Level: {report['confidence_level']}")
            print(f"   • Task Completed: {'✅' if report['task_completed'] else '❌'}")
        
        print(f"\n💬 Agent Communications:")
        for msg in final_state.get("messages", []):
            print(f"   • {msg}")
        
        print(f"\n📁 Generated Files in: {OUTPUT_DIR / task_id}")
        
        return final_state
        
    except Exception as e:
        print(f"\n❌ Workflow failed with error: {str(e)}")
        return None

# ============= DEMO EXECUTION =============

async def main():
    """Run demo automation workflows"""
    
    # Example 1: Web automation
    print("\n" + "🌐 "*20)
    print("DEMO 1: WEB AUTOMATION")
    print("🌐 "*20)
    
    await run_automation_workflow(
        instruction="Automate sending an email in Outlook mobile application",
        platform="mobile"
    )
    
    # Wait a bit between demos
    await asyncio.sleep(2)
    
    # Example 2: Mobile automation
    print("\n\n" + "📱 "*20)
    print("DEMO 2: MOBILE AUTOMATION")
    print("📱 "*20)
    
    await run_automation_workflow(
        instruction="Automate creating a new contact in mobile Contacts app",
        platform="mobile"
    )
    
    print("\n" + "="*60)
    print("🎉 DEMO COMPLETED!")
    print(f"Check the '{OUTPUT_DIR}' directory for generated outputs")
    print("="*60)

if __name__ == "__main__":
    # Run the demo
    asyncio.run(main())