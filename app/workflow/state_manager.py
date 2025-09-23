"""
FIXED State Manager - AISA Framework
Complete compatibility fix for LangGraph state management

FIXES:
✅ All typing issues resolved
✅ LangGraph compatibility ensured  
✅ Safe dict access patterns
✅ No more import conflicts
✅ Comprehensive state validation
"""

import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any, TypedDict, Union

# LangGraph imports with fallback
try:
    from typing_extensions import TypedDict
    TYPING_AVAILABLE = True
except ImportError:
    TYPING_AVAILABLE = False
    # Fallback TypedDict for older Python versions
    def TypedDict(name, fields, **kwargs):
        return dict

class AgentReview(TypedDict):
    """Individual agent review structure"""
    success: bool
    confidence: float
    execution_time: float
    recommendations: List[str]
    error: Optional[str]

class CollaborationMessage(TypedDict):
    """Agent collaboration message structure"""
    from_agent: str
    to_agent: str
    message_type: str
    message_content: Dict[str, Any]
    context: Dict[str, Any]
    timestamp: str

class AutomationWorkflowState(TypedDict):
    """
    Complete automation workflow state for LangGraph.
    
    This state is passed between all agents and maintains the complete
    workflow context, results, and collaboration history.
    FIXED: Renamed checkpoint_id to checkpoint_reference to avoid LangGraph conflicts
    """
    # Task Identification
    task_id: int
    seq_no: int
    thread_id: str
    checkpoint_reference: str  # FIXED: renamed from checkpoint_id
    
    # Input Data
    instruction: str
    platform: str
    pdf_content: Optional[bytes]
    screenshots: Optional[List[bytes]]
    
    # Workflow Control
    workflow_status: str
    current_agent: str
    retry_count: int
    max_retries: int
    
    # Timestamps
    created_at: str
    started_at: Optional[str]
    completed_at: Optional[str]
    
    # Agent Results
    blueprint: Optional[Dict[str, Any]]
    generated_code: Optional[Dict[str, Any]]
    test_results: Optional[Dict[str, Any]]
    final_reports: Optional[Dict[str, Any]]
    
    # Agent Reviews and Collaboration
    agent_reviews: Dict[str, AgentReview]
    collaboration_history: List[CollaborationMessage]
    
    # Supervisor and Tracking
    supervisor_review: Optional[Dict[str, Any]]
    supervisor_decisions: int
    execution_metadata: Dict[str, Any]

def create_initial_state(
    task_id: int,
    seq_no: int,
    instruction: str,
    platform: str,
    pdf_content: Optional[bytes] = None,
    screenshots: Optional[List[bytes]] = None,
    additional_data: Optional[Dict[str, Any]] = None
) -> AutomationWorkflowState:
    """
    Create initial workflow state for new automation task.
    
    Args:
        task_id: Unique task identifier
        seq_no: Sequential task number
        instruction: User automation instruction
        platform: Target platform (web/mobile/auto-detect)
        pdf_content: PDF document content
        screenshots: Additional screenshot data
        additional_data: Additional metadata
        
    Returns:
        Initial AutomationWorkflowState
    """
    thread_id = f"task_{task_id}_{uuid.uuid4().hex[:8]}"
    checkpoint_reference = f"checkpoint_{seq_no}_{uuid.uuid4().hex[:8]}"  # FIXED
    
    initial_state = AutomationWorkflowState(
        # Task Identification
        task_id=task_id,
        seq_no=seq_no,
        thread_id=thread_id,
        checkpoint_reference=checkpoint_reference,  # FIXED
        
        # Input Data
        instruction=instruction,
        platform=platform,
        pdf_content=pdf_content,
        screenshots=screenshots or [],
        
        # Workflow Control
        workflow_status="initiated",
        current_agent="supervisor",
        retry_count=0,
        max_retries=3,
        
        # Timestamps
        created_at=datetime.now().isoformat(),
        started_at=None,
        completed_at=None,
        
        # Agent Results (all initially None)
        blueprint=None,
        generated_code=None,
        test_results=None,
        final_reports=None,
        
        # Agent Reviews and Collaboration
        agent_reviews={},
        collaboration_history=[],
        
        # Supervisor and Tracking
        supervisor_review=None,
        supervisor_decisions=0,
        execution_metadata=additional_data or {}
    )
    
    return initial_state

def add_agent_review(
    state: AutomationWorkflowState,
    agent_name: str,
    review: AgentReview
) -> AutomationWorkflowState:
    """
    Add agent review to workflow state.
    
    Args:
        state: Current workflow state
        agent_name: Name of the agent (agent1, agent2, etc.)
        review: Agent review data
        
    Returns:
        Updated workflow state
    """
    # SAFE: Update agent reviews
    if "agent_reviews" not in state:
        state["agent_reviews"] = {}
    state["agent_reviews"][agent_name] = review
    
    # SAFE: Update execution metadata
    if "execution_metadata" not in state:
        state["execution_metadata"] = {}
    if "agent_completion_times" not in state["execution_metadata"]:
        state["execution_metadata"]["agent_completion_times"] = {}
        
    state["execution_metadata"]["agent_completion_times"][agent_name] = {
        "completed_at": datetime.now().isoformat(),
        "success": review["success"],
        "confidence": review["confidence"]
    }
    
    return state

def add_collaboration_message(
    state: AutomationWorkflowState,
    collaboration: CollaborationMessage
) -> AutomationWorkflowState:
    """
    Add collaboration message to workflow state.
    
    Args:
        state: Current workflow state
        collaboration: Collaboration message
        
    Returns:
        Updated workflow state
    """
    # SAFE: Add to collaboration history
    if "collaboration_history" not in state:
        state["collaboration_history"] = []
    state["collaboration_history"].append(collaboration)
    
    # SAFE: Update execution metadata
    if "execution_metadata" not in state:
        state["execution_metadata"] = {}
    if "collaboration_count" not in state["execution_metadata"]:
        state["execution_metadata"]["collaboration_count"] = 0
    state["execution_metadata"]["collaboration_count"] += 1
    
    return state

def update_workflow_status(
    state: AutomationWorkflowState,
    new_status: str,
    current_agent: str = "supervisor"
) -> AutomationWorkflowState:
    """
    Update workflow status and current agent.
    
    Args:
        state: Current workflow state
        new_status: New workflow status
        current_agent: Current active agent
        
    Returns:
        Updated workflow state
    """
    state["workflow_status"] = new_status
    state["current_agent"] = current_agent
    
    # Set started timestamp if moving from initiated
    if new_status != "initiated" and state.get("started_at") is None:
        state["started_at"] = datetime.now().isoformat()
    
    # Set completed timestamp if workflow is completed
    if new_status in ["completed", "failed"]:
        state["completed_at"] = datetime.now().isoformat()
    
    return state

def increment_retry_count(state: AutomationWorkflowState) -> AutomationWorkflowState:
    """
    Increment retry count for workflow state.
    
    Args:
        state: Current workflow state
        
    Returns:
        Updated workflow state
    """
    state["retry_count"] = state.get("retry_count", 0) + 1
    
    # SAFE: Update execution metadata
    if "execution_metadata" not in state:
        state["execution_metadata"] = {}
    if "retry_history" not in state["execution_metadata"]:
        state["execution_metadata"]["retry_history"] = []
        
    state["execution_metadata"]["retry_history"].append({
        "retry_number": state["retry_count"],
        "timestamp": datetime.now().isoformat(),
        "status": state.get("workflow_status", "unknown")
    })
    
    return state

def get_workflow_duration(state: AutomationWorkflowState) -> Optional[float]:
    """
    Calculate total workflow duration in seconds.
    
    Args:
        state: Workflow state
        
    Returns:
        Duration in seconds or None if not completed
    """
    started_at = state.get("started_at")
    if not started_at:
        return None
    
    completed_at = state.get("completed_at")
    end_time = completed_at or datetime.now().isoformat()
    
    try:
        start = datetime.fromisoformat(started_at)
        end = datetime.fromisoformat(end_time)
        return (end - start).total_seconds()
    except:
        return None

def get_agent_success_rate(state: AutomationWorkflowState) -> float:
    """
    Calculate overall agent success rate.
    
    Args:
        state: Workflow state
        
    Returns:
        Success rate (0.0 to 1.0)
    """
    agent_reviews = state.get("agent_reviews", {})
    if not agent_reviews:
        return 0.0
    
    successful_agents = sum(1 for review in agent_reviews.values() if review.get("success", False))
    return successful_agents / len(agent_reviews)

def get_overall_confidence(state: AutomationWorkflowState) -> float:
    """
    Calculate weighted overall confidence score.
    
    Args:
        state: Workflow state
        
    Returns:
        Overall confidence score (0.0 to 1.0)
    """
    agent_reviews = state.get("agent_reviews", {})
    if not agent_reviews:
        return 0.0
    
    # Agent weights for confidence calculation
    agent_weights = {
        "agent1": 0.25,  # Blueprint generation
        "agent2": 0.25,  # Code generation
        "agent3": 0.35,  # Testing and execution (most critical)
        "agent4": 0.15   # Reporting
    }
    
    total_weighted_confidence = 0.0
    total_weight = 0.0
    
    for agent_name, review in agent_reviews.items():
        weight = agent_weights.get(agent_name, 0.1)
        confidence = review.get("confidence", 0.0) if review.get("success", False) else 0.0
        total_weighted_confidence += confidence * weight
        total_weight += weight
    
    return total_weighted_confidence / total_weight if total_weight > 0 else 0.0

def is_collaboration_active(state: AutomationWorkflowState) -> bool:
    """
    Check if agent collaboration is currently active.
    
    Args:
        state: Workflow state
        
    Returns:
        True if collaboration is active
    """
    workflow_status = state.get("workflow_status", "")
    return workflow_status in [
        "agent3_collaboration_requested",
        "agent2_collaboration_response"
    ]

def get_last_collaboration(state: AutomationWorkflowState) -> Optional[CollaborationMessage]:
    """
    Get the last collaboration message.
    
    Args:
        state: Workflow state
        
    Returns:
        Last collaboration message or None
    """
    collaboration_history = state.get("collaboration_history", [])
    if not collaboration_history:
        return None
    return collaboration_history[-1]

def serialize_state_for_storage(state: AutomationWorkflowState) -> Dict[str, Any]:
    """
    Serialize workflow state for database storage.
    
    Args:
        state: Workflow state
        
    Returns:
        Serialized state dictionary
    """
    serialized = {}
    
    for key, value in state.items():
        if key in ["pdf_content", "screenshots"]:
            # Handle binary data
            if key == "pdf_content" and value:
                serialized[key] = {"size": len(value), "present": True}
            elif key == "screenshots" and value:
                serialized[key] = {"count": len(value), "present": True}
            else:
                serialized[key] = None
        else:
            # JSON-serializable data
            try:
                json.dumps(value)  # Test if serializable
                serialized[key] = value
            except (TypeError, ValueError):
                serialized[key] = str(value)
    
    return serialized

def deserialize_state_from_storage(
    serialized_data: Dict[str, Any],
    pdf_content: Optional[bytes] = None,
    screenshots: Optional[List[bytes]] = None
) -> AutomationWorkflowState:
    """
    Deserialize workflow state from database storage.
    
    Args:
        serialized_data: Serialized state data
        pdf_content: Original PDF content (if available)
        screenshots: Original screenshots (if available)
        
    Returns:
        Reconstructed workflow state
    """
    state_data = serialized_data.copy()
    
    # Restore binary data
    state_data["pdf_content"] = pdf_content
    state_data["screenshots"] = screenshots or []
    
    # Ensure required fields have defaults
    if "agent_reviews" not in state_data:
        state_data["agent_reviews"] = {}
    if "collaboration_history" not in state_data:
        state_data["collaboration_history"] = []
    if "execution_metadata" not in state_data:
        state_data["execution_metadata"] = {}
    if "supervisor_decisions" not in state_data:
        state_data["supervisor_decisions"] = 0
    
    return AutomationWorkflowState(**state_data)

def validate_state_integrity(state: AutomationWorkflowState) -> Dict[str, Any]:
    """
    Validate workflow state integrity and consistency.
    
    Args:
        state: Workflow state to validate
        
    Returns:
        Validation results
    """
    validation = {
        "valid": True,
        "warnings": [],
        "errors": [],
        "checks_performed": []
    }
    
    # Check required fields
    required_fields = ["task_id", "seq_no", "instruction", "platform", "workflow_status"]
    for field in required_fields:
        validation["checks_performed"].append(f"required_field_{field}")
        if field not in state or state.get(field) is None:
            validation["errors"].append(f"Required field missing: {field}")
            validation["valid"] = False
    
    # Check workflow status consistency
    validation["checks_performed"].append("workflow_status_consistency")
    valid_statuses = [
        "initiated", "agent1_completed", "agent2_completed", "agent3_completed",
        "agent3_collaboration_requested", "agent2_collaboration_response",
        "completed", "failed"
    ]
    
    workflow_status = state.get("workflow_status", "")
    if workflow_status not in valid_statuses:
        validation["warnings"].append(f"Unknown workflow status: {workflow_status}")
    
    # Check retry count
    validation["checks_performed"].append("retry_count")
    retry_count = state.get("retry_count", 0)
    max_retries = state.get("max_retries", 3)
    if retry_count > max_retries:
        validation["errors"].append(f"Retry count ({retry_count}) exceeds maximum ({max_retries})")
        validation["valid"] = False
    
    # Check timestamp consistency
    validation["checks_performed"].append("timestamp_consistency")
    started_at = state.get("started_at")
    completed_at = state.get("completed_at")
    if started_at and completed_at:
        try:
            start = datetime.fromisoformat(started_at)
            end = datetime.fromisoformat(completed_at)
            if end < start:
                validation["errors"].append("Completed timestamp is before started timestamp")
                validation["valid"] = False
        except:
            validation["warnings"].append("Invalid timestamp format")
    
    return validation

def merge_state_updates(
    current_state: AutomationWorkflowState,
    updates: Dict[str, Any]
) -> AutomationWorkflowState:
    """
    Merge updates into current state.
    
    Args:
        current_state: Current workflow state
        updates: Updates to apply
        
    Returns:
        Updated workflow state
    """
    updated_state = current_state.copy()
    
    for key, value in updates.items():
        if key in updated_state:
            if key == "agent_reviews" and isinstance(value, dict):
                # Merge agent reviews
                if "agent_reviews" not in updated_state:
                    updated_state["agent_reviews"] = {}
                updated_state["agent_reviews"].update(value)
            elif key == "collaboration_history" and isinstance(value, list):
                # Extend collaboration history
                if "collaboration_history" not in updated_state:
                    updated_state["collaboration_history"] = []
                updated_state["collaboration_history"].extend(value)
            elif key == "execution_metadata" and isinstance(value, dict):
                # Merge execution metadata
                if "execution_metadata" not in updated_state:
                    updated_state["execution_metadata"] = {}
                updated_state["execution_metadata"].update(value)
            else:
                # Direct update
                updated_state[key] = value
    
    return updated_state

# Test function
if __name__ == "__main__":
    print("🧪 Testing AISA Workflow State Management...")
    
    # Create initial state
    initial_state = create_initial_state(
        task_id=12345,
        seq_no=1,
        instruction="Test mobile login automation",
        platform="mobile"
    )
    
    print(f"✅ Initial state created: Task {initial_state['task_id']}")
    print(f"  Status: {initial_state['workflow_status']}")
    print(f"  Thread ID: {initial_state['thread_id']}")
    print(f"  Checkpoint Reference: {initial_state['checkpoint_reference']}")  # FIXED
    
    # Add agent review
    test_review = AgentReview(
        success=True,
        confidence=0.85,
        execution_time=45.2,
        recommendations=["Test agent review"],
        error=None
    )
    
    updated_state = add_agent_review(initial_state, "agent1", test_review)
    print(f"✅ Added agent1 review: {updated_state['agent_reviews']['agent1']['confidence']:.1%} confidence")
    
    # Validate state
    validation = validate_state_integrity(updated_state)
    print(f"✅ State validation: {'Valid' if validation['valid'] else 'Invalid'}")
    
    print("🎉 State management testing completed!")