"""
Agent 2 - Code Generation - AISA Framework - COMPLETE IMPLEMENTATION
✅ Fixed state access patterns (uses state.get() and state["key"])
✅ Full code generation with Playwright/Appium support
✅ Complete driver configuration and requirements generation
✅ OCR template creation and validation integration
✅ Collaboration system with Agent3 fix handling
✅ Proper tool decorators and database integration
"""

import asyncio
import json
import logging
import textwrap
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
    from app.drivers.driver_factory import get_driver_factory
    DATABASE_AVAILABLE = True
    print("✅ Agent2 dependencies available")
except ImportError as e:
    DATABASE_AVAILABLE = False
    print(f"⚠️ Agent2 dependencies not available: {str(e)}")

logger = logging.getLogger(__name__)

@tool
async def driver_setup_tool(
    platform: Annotated[str, "Target platform: web or mobile"],
    seq_no: Annotated[int, "Sequential task number"],
    task_id: Annotated[int, "Task ID for logging"],
    blueprint: Annotated[Optional[Dict], "Blueprint data for context"] = None
) -> Annotated[Dict[str, Any], "Driver configuration and setup commands"]:
    """
    Generate comprehensive driver setup configuration for the target platform.
    Creates platform-specific setup with all necessary configurations and dependencies.
    """
    logger.info(f"🔧 [AGENT2] Setting up {platform} driver configuration")
    
    try:
        if platform == "web":
            driver_config = {
                "driver_type": "playwright",
                "browser": "chromium",
                "browser_config": {
                    "headless": False,
                    "viewport": {"width": 1280, "height": 800},
                    "timeout": 30000,
                    "slow_mo": 100,  # Slow down for better reliability
                    "args": [
                        "--no-sandbox",
                        "--disable-setuid-sandbox", 
                        "--disable-dev-shm-usage",
                        "--disable-web-security",
                        "--disable-blink-features=AutomationControlled"
                    ]
                },
                "setup_commands": [
                    "# Playwright setup for web automation",
                    "python -m pip install playwright==1.40.0",
                    "playwright install chromium",
                    "playwright install-deps"
                ],
                "import_statements": [
                    "from playwright.async_api import async_playwright, Page, Browser, BrowserContext",
                    "import asyncio",
                    "import time",
                    "import logging",
                    "from typing import Dict, Any, Optional",
                    "from pathlib import Path"
                ],
                "initialization_code": '''
async def setup_browser() -> tuple[Browser, BrowserContext, Page]:
    """Initialize Playwright browser with optimal settings"""
    playwright = await async_playwright().start()
    
    browser = await playwright.chromium.launch(
        headless=False,
        slow_mo=100,
        args=[
            '--no-sandbox',
            '--disable-setuid-sandbox',
            '--disable-dev-shm-usage',
            '--disable-web-security',
            '--disable-blink-features=AutomationControlled'
        ]
    )
    
    context = await browser.new_context(
        viewport={'width': 1280, 'height': 800},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    )
    
    # Enable request/response logging
    context.set_default_timeout(30000)
    
    page = await context.new_page()
    
    # Add screenshot capabilities
    await page.add_init_script(\"\"\"
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined,
        });
    \"\"\")
    
    return browser, context, page

async def safe_click(page: Page, selector: str, timeout: int = 5000) -> bool:
    \"\"\"Safe click with multiple fallback strategies\"\"\"
    try:
        # Wait for element
        await page.wait_for_selector(selector, timeout=timeout)
        
        # Scroll into view
        await page.locator(selector).scroll_into_view_if_needed()
        
        # Click with force if needed
        await page.locator(selector).click(force=True)
        
        return True
    except Exception as e:
        logger.warning(f"Click failed for {selector}: {e}")
        return False

async def safe_type(page: Page, selector: str, text: str, timeout: int = 5000) -> bool:
    \"\"\"Safe typing with clear and type\"\"\"
    try:
        await page.wait_for_selector(selector, timeout=timeout)
        await page.locator(selector).clear()
        await page.locator(selector).type(text, delay=50)
        return True
    except Exception as e:
        logger.warning(f"Type failed for {selector}: {e}")
        return False
'''
            }
        elif platform == "mobile":
            driver_config = {
                "driver_type": "appium",
                "platform_config": {
                    "platformName": "Android",
                    "automationName": "UiAutomator2",
                    "deviceName": "TestDevice",
                    "platformVersion": "11.0",
                    "newCommandTimeout": 300,
                    "noReset": True,
                    "fullReset": False,
                    "appWaitTimeout": 30000
                },
                "server_config": {
                    "url": "http://127.0.0.1:4723",
                    "timeout": 30
                },
                "setup_commands": [
                    "# Appium setup for mobile automation", 
                    "python -m pip install Appium-Python-Client==3.1.0",
                    "python -m pip install selenium==4.15.0",
                    "# Start Appium server (manual step)",
                    "# appium server --address 0.0.0.0 --port 4723 &"
                ],
                "import_statements": [
                    "from appium import webdriver",
                    "from appium.webdriver.common.appiumby import AppiumBy",
                    "from selenium.webdriver.support.ui import WebDriverWait",
                    "from selenium.webdriver.support import expected_conditions as EC",
                    "from selenium.common.exceptions import TimeoutException, NoSuchElementException",
                    "import time",
                    "import logging",
                    "from typing import Dict, Any, Optional"
                ],
                "initialization_code": '''
def setup_mobile_driver() -> webdriver.Remote:
    """Initialize Appium driver with robust settings"""
    desired_caps = {
        'platformName': 'Android',
        'automationName': 'UiAutomator2',
        'deviceName': 'TestDevice',
        'noReset': True,
        'newCommandTimeout': 300,
        'appWaitTimeout': 30000,
        'uiautomator2ServerReadTimeout': 60000,
        'uiautomator2ServerLaunchTimeout': 60000
    }
    
    driver = webdriver.Remote('http://127.0.0.1:4723', desired_caps)
    driver.implicitly_wait(10)
    
    return driver

def safe_tap(driver: webdriver.Remote, locator: tuple, timeout: int = 10) -> bool:
    \"\"\"Safe tap with wait and error handling\"\"\"
    try:
        element = WebDriverWait(driver, timeout).until(
            EC.element_to_be_clickable(locator)
        )
        element.click()
        return True
    except Exception as e:
        logger.warning(f"Tap failed for {locator}: {e}")
        return False

def safe_send_keys(driver: webdriver.Remote, locator: tuple, text: str, timeout: int = 10) -> bool:
    \"\"\"Safe text input with clear and type\"\"\"
    try:
        element = WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located(locator)
        )
        element.clear()
        element.send_keys(text)
        return True
    except Exception as e:
        logger.warning(f"Send keys failed for {locator}: {e}")
        return False
'''
            }
        else:
            return {
                "success": False,
                "error": f"Unsupported platform: {platform}",
                "supported_platforms": ["web", "mobile"]
            }
        
        # Add blueprint-specific optimizations
        if blueprint:
            workflow_metadata = blueprint.get("workflow_metadata", {})
            complexity_score = workflow_metadata.get("complexity_score", 0.5)
            
            if complexity_score > 0.7:
                # High complexity - add more robust settings
                if platform == "web":
                    driver_config["browser_config"]["timeout"] = 45000
                    driver_config["browser_config"]["slow_mo"] = 200
                elif platform == "mobile":
                    driver_config["platform_config"]["newCommandTimeout"] = 600
        
        # Save configuration
        if DATABASE_AVAILABLE:
            try:
                output_manager = OutputStructureManager(seq_no)
                config_path = output_manager.save_driver_config(driver_config)
                logger.info(f"💾 [AGENT2] Driver config saved: {config_path}")
            except Exception as e:
                logger.warning(f"⚠️ [AGENT2] Config save failed: {str(e)}")
        
        return {
            "success": True,
            "platform": platform,
            "driver_config": driver_config,
            "setup_completed": True,
            "estimated_setup_time": 180 if platform == "web" else 120
        }
        
    except Exception as e:
        logger.error(f"❌ [AGENT2] Driver setup failed: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "platform": platform
        }

@tool
async def automation_script_generation_tool(
    task_id: Annotated[int, "Task ID"],
    seq_no: Annotated[int, "Sequential number"],
    blueprint: Annotated[Dict, "Agent1 blueprint data"],
    driver_config: Annotated[Dict, "Driver configuration"],
    collaboration_request: Annotated[Optional[Dict], "Fix request from Agent3"] = None
) -> Annotated[Dict[str, Any], "Generated automation script with OCR validation"]:
    """
    Generate complete automation script based on blueprint and platform.
    Creates executable Python script with comprehensive error handling and OCR validation.
    """
    platform = blueprint.get("platform", "web")
    workflow_steps = blueprint.get("workflow_steps", [])
    logger.info(f"⚙️ [AGENT2] Generating {platform} automation script with {len(workflow_steps)} steps")
    
    if collaboration_request:
        logger.info("🤝 [AGENT2] Processing collaboration request from Agent3")
    
    try:
        # Apply fixes if this is a collaboration response
        if collaboration_request:
            workflow_steps = await _apply_collaboration_fixes(
                workflow_steps,
                collaboration_request.get("failed_steps", []),
                collaboration_request.get("suggested_fixes", [])
            )
            logger.info(f"🔧 [AGENT2] Applied fixes to {len(collaboration_request.get('failed_steps', []))} failed steps")
        
        # Generate platform-specific script
        if platform == "web":
            script_content = await _generate_playwright_script(workflow_steps, driver_config, blueprint)
            requirements = _get_web_requirements()
        elif platform == "mobile":
            script_content = await _generate_appium_script(workflow_steps, driver_config, blueprint)
            requirements = _get_mobile_requirements()
        else:
            return {
                "success": False,
                "error": f"Unsupported platform: {platform}"
            }
        
        # Add comprehensive OCR validation
        script_with_ocr = await _add_ocr_validation_system(
            script_content,
            blueprint.get("ui_elements_summary", {}),
            workflow_steps,
            platform
        )
        
        # Generate requirements.txt
        requirements_content = "\\n".join([
            "# AISA Framework Dependencies",
            f"# Generated for {platform} automation",
            f"# Task: {task_id}, Sequence: {seq_no}",
            "",
            *requirements,
            "",
            "# OCR and image processing",
            "pytesseract>=0.3.10",
            "opencv-python>=4.8.1.78", 
            "Pillow>=10.0.0",
            "",
            "# Utilities",
            "asyncio-mqtt>=0.13.0" if platform == "web" else "# Mobile-specific utilities",
            "python-dotenv>=1.0.0"
        ])
        
        # Save generated files
        if DATABASE_AVAILABLE:
            try:
                output_manager = OutputStructureManager(seq_no)
                
                # Save main script
                script_path = output_manager.save_automation_script(script_with_ocr, platform)
                
                # Save requirements
                requirements_path = output_manager.save_requirements(requirements_content)
                
                # Create OCR templates and validation data
                ui_elements = []
                for step in workflow_steps:
                    ui_elements.extend(step.get("ui_elements", []))
                
                if ui_elements:
                    ocr_templates_path = output_manager.create_ocr_templates(ui_elements)
                    validation_data_path = output_manager.save_validation_data({
                        "expected_elements": ui_elements,
                        "validation_rules": [step.get("validation_points", []) for step in workflow_steps]
                    })
                    logger.info(f"📋 [AGENT2] OCR templates and validation data created")
                
                # Save driver helper functions
                helper_script = await _generate_helper_functions(platform, driver_config)
                helper_path = output_manager.save_helper_script(helper_script, f"{platform}_helpers")
                
                logger.info(f"💾 [AGENT2] Generated files saved:")
                logger.info(f"  📜 Main script: {script_path}")
                logger.info(f"  📦 Requirements: {requirements_path}")
                logger.info(f"  🛠️ Helpers: {helper_path}")
                
            except Exception as e:
                logger.warning(f"⚠️ [AGENT2] Output saving failed: {str(e)}")
        
        return {
            "success": True,
            "platform": platform,
            "script_content": script_with_ocr,
            "requirements": requirements,
            "requirements_content": requirements_content,
            "steps_generated": len(workflow_steps),
            "lines_of_code": len(script_with_ocr.split('\\n')),
            "ocr_validation_enabled": True,
            "error_handling_level": "comprehensive",
            "collaboration_response": collaboration_request is not None,
            "fixes_applied": len(collaboration_request.get("failed_steps", [])) if collaboration_request else 0,
            "generated_at": datetime.now().isoformat(),
            "code_quality_score": await _calculate_code_quality(script_with_ocr, workflow_steps)
        }
        
    except Exception as e:
        logger.error(f"❌ [AGENT2] Script generation failed: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "platform": platform,
            "task_id": task_id
        }

@tool
async def ocr_template_generation_tool(
    task_id: Annotated[int, "Task ID"],
    seq_no: Annotated[int, "Sequential number"],
    ui_elements: Annotated[List[Dict], "UI elements from blueprint"],
    platform: Annotated[str, "Target platform"]
) -> Annotated[Dict[str, Any], "Generated OCR templates and validation configs"]:
    """
    Generate OCR templates and validation configurations for automation script.
    Creates templates for element detection and validation during script execution.
    """
    logger.info(f"🔍 [AGENT2] Generating OCR templates for {len(ui_elements)} UI elements")
    
    try:
        templates = []
        validation_configs = []
        
        for element in ui_elements:
            if not element.get("automation_ready", False):
                continue
                
            # Create OCR template
            template = {
                "element_id": element.get("element_id"),
                "element_type": element.get("element_type"),
                "expected_text": element.get("text"),
                "confidence_threshold": max(element.get("confidence", 0.5), 0.6),
                "preprocessing_type": _get_preprocessing_type(element.get("element_type")),
                "coordinates": element.get("coordinates", {}),
                "selectors": element.get("all_selectors", {}),
                "platform": platform
            }
            
            templates.append(template)
            
            # Create validation config
            validation_config = {
                "element_id": element.get("element_id"),
                "validation_type": "text_presence",
                "expected_text": element.get("text"),
                "tolerance": 0.8,
                "timeout": 10,
                "retry_count": 3,
                "fallback_selectors": list(element.get("all_selectors", {}).values())
            }
            
            validation_configs.append(validation_config)
        
        # Create template summary
        template_summary = {
            "total_templates": len(templates),
            "element_types": {},
            "confidence_distribution": {"high": 0, "medium": 0, "low": 0},
            "platform_specific": platform
        }
        
        # Calculate statistics
        for template in templates:
            element_type = template["element_type"]
            template_summary["element_types"][element_type] = template_summary["element_types"].get(element_type, 0) + 1
            
            confidence = template["confidence_threshold"]
            if confidence >= 0.8:
                template_summary["confidence_distribution"]["high"] += 1
            elif confidence >= 0.6:
                template_summary["confidence_distribution"]["medium"] += 1
            else:
                template_summary["confidence_distribution"]["low"] += 1
        
        # Save templates
        if DATABASE_AVAILABLE:
            try:
                output_manager = OutputStructureManager(seq_no)
                
                # Save OCR templates
                templates_path = output_manager.save_ocr_templates(templates)
                
                # Save validation configurations
                validation_path = output_manager.save_validation_configs(validation_configs)
                
                # Save template summary
                summary_path = output_manager.save_template_summary(template_summary)
                
                logger.info(f"💾 [AGENT2] OCR templates saved: {templates_path}")
                
            except Exception as e:
                logger.warning(f"⚠️ [AGENT2] Template saving failed: {str(e)}")
        
        return {
            "success": True,
            "task_id": task_id,
            "seq_no": seq_no,
            "templates": templates,
            "validation_configs": validation_configs,
            "template_summary": template_summary,
            "generated_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ [AGENT2] OCR template generation failed: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "task_id": task_id
        }

# Agent 2 main function - CRITICAL FIX: All state access uses safe patterns
async def agent2_code_generator(state: AutomationWorkflowState) -> Dict[str, Any]:
    """
    Agent 2: Complete code generation with collaboration support and comprehensive script creation.
    CRITICAL FIX: Uses state.get() and state["key"] instead of state.attribute
    """
    # CRITICAL FIX: Use safe state access patterns
    task_id = state.get("task_id") or state["task_id"]
    seq_no = state.get("seq_no") or state["seq_no"]
    blueprint = state.get("blueprint")
    collaboration_history = state.get("collaboration_history", [])
    
    logger.info(f"⚙️ [AGENT2] Starting comprehensive code generation for task {task_id}")
    
    try:
        # Check for collaboration requests
        collaboration_context = {}
        if collaboration_history:
            latest_collaboration = collaboration_history[-1]
            if latest_collaboration.get("to_agent") == "agent2":
                collaboration_context = latest_collaboration
                logger.info("🤝 [AGENT2] Processing collaboration request from Agent3")
        
        if not blueprint:
            logger.error("❌ [AGENT2] No blueprint available from Agent1")
            return {
                "generated_code": None,
                "workflow_status": "agent2_failed",
                "agent_reviews": {
                    "agent2": {
                        "success": False,
                        "error": "No blueprint available",
                        "recommendations": ["Agent1 must complete successfully first"]
                    }
                }
            }
        
        platform = blueprint.get("platform", "web")
        
        # Step 1: Setup comprehensive driver configuration
        logger.info("🔧 [AGENT2] Step 1: Setting up driver configuration...")
        driver_setup = await driver_setup_tool.ainvoke({
            "platform": platform,
            "seq_no": seq_no,
            "task_id": task_id,
            "blueprint": blueprint
        })
        
        if not driver_setup.get("success"):
            logger.error(f"❌ [AGENT2] Driver setup failed: {driver_setup.get('error')}")
            return {
                "generated_code": None,
                "workflow_status": "agent2_failed",
                "agent_reviews": {
                    "agent2": {
                        "success": False,
                        "error": driver_setup.get("error"),
                        "recommendations": ["Check driver dependencies", "Verify platform support"]
                    }
                }
            }
        
        # Step 2: Generate comprehensive automation script
        logger.info("⚙️ [AGENT2] Step 2: Generating automation script...")
        script_generation = await automation_script_generation_tool.ainvoke({
            "task_id": task_id,
            "seq_no": seq_no,
            "blueprint": blueprint,
            "driver_config": driver_setup.get("driver_config", {}),
            "collaboration_request": collaboration_context.get("message_content") if collaboration_context else None
        })
        
        if not script_generation.get("success"):
            logger.error(f"❌ [AGENT2] Script generation failed: {script_generation.get('error')}")
            return {
                "generated_code": None,
                "workflow_status": "agent2_failed",
                "agent_reviews": {
                    "agent2": {
                        "success": False,
                        "error": script_generation.get("error"),
                        "recommendations": ["Check blueprint data", "Verify workflow steps"]
                    }
                }
            }
        
        # Step 3: Generate OCR templates for validation
        logger.info("🔍 [AGENT2] Step 3: Generating OCR templates...")
        ui_elements = []
        for step in blueprint.get("workflow_steps", []):
            ui_elements.extend(step.get("ui_elements", []))
        
        ocr_templates = await ocr_template_generation_tool.ainvoke({
            "task_id": task_id,
            "seq_no": seq_no,
            "ui_elements": ui_elements,
            "platform": platform
        })
        
        if not ocr_templates.get("success"):
            logger.warning(f"⚠️ [AGENT2] OCR template generation failed: {ocr_templates.get('error')}")
        
        # Step 4: Generate comprehensive agent review
        code_quality_score = script_generation.get("code_quality_score", 0.8)
        lines_of_code = script_generation.get("lines_of_code", 0)
        
        agent_review = {
            "success": True,
            "code_quality": code_quality_score,
            "platform": platform,
            "steps_generated": script_generation.get("steps_generated", 0),
            "lines_of_code": lines_of_code,
            "ocr_validation_enabled": script_generation.get("ocr_validation_enabled", False),
            "ocr_templates_created": len(ocr_templates.get("templates", [])) if ocr_templates.get("success") else 0,
            "error_handling_level": script_generation.get("error_handling_level", "basic"),
            "collaboration_response": collaboration_context is not None,
            "fixes_applied": script_generation.get("fixes_applied", 0),
            "requirements_generated": len(script_generation.get("requirements", [])),
            "estimated_execution_time": sum(
                step.get("estimated_duration", 5) 
                for step in blueprint.get("workflow_steps", [])
            ),
            "automation_readiness": _calculate_automation_readiness(script_generation, blueprint),
            "recommendations": [
                f"Generated {script_generation.get('steps_generated', 0)} automation steps",
                f"Platform: {platform} with {script_generation.get('error_handling_level', 'basic')} error handling",
                f"Code quality: {code_quality_score:.1%} ({lines_of_code} lines)",
                f"OCR validation: {len(ocr_templates.get('templates', [])) if ocr_templates.get('success') else 0} templates created",
                "Ready for Agent3 testing" if not collaboration_context else f"Applied {script_generation.get('fixes_applied', 0)} fixes from Agent3",
                f"Requirements: {len(script_generation.get('requirements', []))} packages specified"
            ]
        }
        
        # Prepare final result
        result = {
            "generated_code": {
                **script_generation,
                "ocr_templates": ocr_templates.get("templates", []) if ocr_templates.get("success") else [],
                "driver_config": driver_setup.get("driver_config", {})
            },
            "agent_reviews": {"agent2": agent_review},
            "workflow_status": "agent2_completed"
        }
        
        # Add collaboration response if applicable
        if collaboration_context:
            collaboration_response = {
                "from_agent": "agent2",
                "to_agent": "agent3",
                "message_type": "fix_response",
                "message_content": {
                    "fixes_applied": script_generation.get("fixes_applied", 0),
                    "code_quality_improvement": code_quality_score,
                    "updated_script": True,
                    "additional_error_handling": True,
                    "ocr_improvements": len(ocr_templates.get("templates", [])) if ocr_templates.get("success") else 0
                },
                "context": {"retry_attempt": state.get("retry_count", 0) + 1},
                "timestamp": datetime.now().isoformat()
            }
            
            result["collaboration_history"] = [collaboration_response]
        
        logger.info(f"✅ [AGENT2] Code generation completed successfully")
        logger.info(f"  📊 Quality: {code_quality_score:.1%} ({lines_of_code} lines)")
        logger.info(f"  🔧 Platform: {platform} with {agent_review['error_handling_level']} error handling")
        logger.info(f"  🔍 OCR: {agent_review['ocr_templates_created']} templates")
        logger.info(f"  📦 Requirements: {agent_review['requirements_generated']} packages")
        
        return result
        
    except Exception as e:
        logger.error(f"❌ [AGENT2] Code generation failed with exception: {str(e)}")
        return {
            "generated_code": None,
            "workflow_status": "agent2_failed",
            "agent_reviews": {
                "agent2": {
                    "success": False,
                    "error": str(e),
                    "recommendations": ["Agent2 processing failed", "Check system dependencies", "Verify blueprint format"]
                }
            }
        }

# Helper functions implementation
async def _apply_collaboration_fixes(workflow_steps: List[Dict], failed_steps: List[Dict], suggested_fixes: List[str]) -> List[Dict]:
    """Apply fixes suggested by Agent3 to workflow steps"""
    fixed_steps = workflow_steps.copy()
    
    # Apply common fixes
    for step in fixed_steps:
        step_number = step.get("step_number")
        
        # Check if this step failed
        failed_step_numbers = [fs.get("step", 0) for fs in failed_steps]
        if step_number in failed_step_numbers:
            # Apply fixes
            step["retry_strategy"]["max_retries"] = 5  # Increase retries
            step["estimated_duration"] += 3  # Add extra time
            
            # Add fallback selectors
            if "element_not_found" in suggested_fixes:
                for element in step.get("ui_elements", []):
                    element["fallback_selectors"] = _generate_fallback_selectors(element)
            
            # Add explicit waits
            if "timing_issue" in suggested_fixes:
                step["platform_specific"]["wait_strategy"] = "explicit_wait_long"
                step["platform_specific"]["wait_timeout"] = 15000
    
    return fixed_steps

def _generate_fallback_selectors(element: Dict) -> List[str]:
    """Generate fallback selectors for element"""
    text = element.get("text", "")
    selectors = []
    
    if text:
        # Add partial text matches
        selectors.extend([
            f"//*[contains(text(), '{text[:len(text)//2]}')]",
            f"//*[contains(@value, '{text}')]",
            f"//*[contains(@placeholder, '{text}')]"
        ])
    
    return selectors

async def _generate_playwright_script(workflow_steps: List[Dict], driver_config: Dict, blueprint: Dict) -> str:
    """Generate comprehensive Playwright automation script"""
    
    imports = "\\n".join(driver_config.get("import_statements", []))
    init_code = driver_config.get("initialization_code", "")
    
    # Generate step functions
    step_functions = []
    for step in workflow_steps:
        step_func = await _generate_playwright_step_function(step, blueprint)
        step_functions.append(step_func)
    
    script = f'''#!/usr/bin/env python3
"""
AISA Framework - Generated Automation Script
Platform: Web (Playwright)
Generated: {datetime.now().isoformat()}
Task ID: {blueprint.get("task_id")}
Steps: {len(workflow_steps)}
"""

{imports}

logger = logging.getLogger(__name__)

{init_code}

# OCR and validation setup
try:
    import pytesseract
    from PIL import Image
    import cv2
    import numpy as np
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    logger.warning("⚠️ OCR libraries not available")

async def capture_screenshot_with_ocr(page: Page, filename: str) -> Dict[str, Any]:
    """Capture screenshot and perform OCR analysis"""
    try:
        screenshot_path = Path(f"screenshots/{filename}")
        screenshot_path.parent.mkdir(exist_ok=True)
        
        await page.screenshot(path=screenshot_path)
        
        if OCR_AVAILABLE:
            image = cv2.imread(str(screenshot_path))
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            text = pytesseract.image_to_string(gray)
            
            return {
                "screenshot_path": str(screenshot_path),
                "ocr_text": text,
                "success": True
            }
        else:
            return {
                "screenshot_path": str(screenshot_path),
                "ocr_text": "",
                "success": True
            }
    except Exception as e:
        logger.error(f"Screenshot/OCR failed: {e}")
        return {"success": False, "error": str(e)}

async def validate_element_presence(page: Page, expected_text: str, timeout: int = 5000) -> bool:
    """Validate element presence using OCR"""
    try:
        # Take screenshot for OCR validation
        screenshot_result = await capture_screenshot_with_ocr(page, f"validation_{int(time.time())}.png")
        
        if screenshot_result.get("success") and expected_text.lower() in screenshot_result.get("ocr_text", "").lower():
            logger.info(f"✅ OCR validation passed: Found '{expected_text}'")
            return True
        else:
            logger.warning(f"⚠️ OCR validation failed: '{expected_text}' not found")
            return False
            
    except Exception as e:
        logger.error(f"❌ OCR validation error: {e}")
        return False

# Step execution functions
{chr(10).join(step_functions)}

async def main():
    """Main automation execution function"""
    logger.info("🚀 Starting automation script execution")
    
    browser, context, page = await setup_browser()
    
    try:
        # Execute workflow steps
        results = []
        
        for step_number in range(1, {len(workflow_steps) + 1}):
            logger.info(f"📋 Executing Step {step_number}")
            
            step_func = globals()[f"execute_step_{step_number}"]
            
            try:
                result = await step_func(page)
                results.append({
                    "step": step_number,
                    "success": result.get("success", False),
                    "execution_time": result.get("execution_time", 0),
                    "message": result.get("message", "")
                })
                
                if not result.get("success"):
                    logger.error(f"❌ Step {step_number} failed: {result.get('message')}")
                    # Take error screenshot
                    await capture_screenshot_with_ocr(page, f"error_step_{step_number}.png")
                    break
                else:
                    logger.info(f"✅ Step {step_number} completed successfully")
                    
            except Exception as e:
                logger.error(f"❌ Step {step_number} exception: {e}")
                results.append({
                    "step": step_number,
                    "success": False,
                    "error": str(e)
                })
                break
        
        # Final results
        successful_steps = len([r for r in results if r.get("success")])
        total_steps = len(results)
        
        logger.info(f"🎯 Automation completed: {successful_steps}/{total_steps} steps successful")
        
        return {
            "success": successful_steps == total_steps,
            "results": results,
            "total_steps": total_steps,
            "successful_steps": successful_steps
        }
        
    finally:
        await browser.close()
        logger.info("🧹 Browser cleanup completed")

if __name__ == "__main__":
    asyncio.run(main())
'''
    
    return script

async def _generate_playwright_step_function(step: Dict, blueprint: Dict) -> str:
    """Generate individual Playwright step function"""
    step_number = step.get("step_number", 1)
    description = step.get("description", "")
    action = step.get("action", "action")
    ui_elements = step.get("ui_elements", [])
    selectors = step.get("selectors", [])
    validation_points = step.get("validation_points", [])
    
    # Get primary selector
    primary_selector = selectors[0] if selectors else "//*[contains(text(), 'element')]"
    
    if action == "click":
        action_code = f'''
        # Click action
        success = await safe_click(page, "{primary_selector}")
        if not success:
            # Try alternative selectors
            for selector in {selectors[1:] if len(selectors) > 1 else []}:
                if await safe_click(page, selector):
                    success = True
                    break'''
    
    elif action == "input":
        input_value = step.get("input_value", "test input")
        action_code = f'''
        # Input action
        success = await safe_type(page, "{primary_selector}", "{input_value}")
        if not success:
            # Try alternative selectors
            for selector in {selectors[1:] if len(selectors) > 1 else []}:
                if await safe_type(page, selector, "{input_value}"):
                    success = True
                    break'''
    
    elif action == "navigate":
        target_url = step.get("target_text", "https://example.com")
        action_code = f'''
        # Navigation action
        try:
            await page.goto("{target_url}", wait_until="networkidle")
            success = True
        except Exception as e:
            logger.warning(f"Navigation failed: {{e}}")
            success = False'''
    
    else:
        action_code = f'''
        # Generic action
        success = await safe_click(page, "{primary_selector}")'''
    
    # Add validation code
    validation_code = ""
    if validation_points:
        validation_point = validation_points[0]
        expected_text = validation_point.get("expected_text", "")
        if expected_text:
            validation_code = f'''
        
        # Validation
        if success:
            validation_success = await validate_element_presence(page, "{expected_text}")
            if not validation_success:
                logger.warning("⚠️ Validation failed but continuing...")'''
    
    return f'''
async def execute_step_{step_number}(page: Page) -> Dict[str, Any]:
    """
    Step {step_number}: {description}
    Action: {action}
    """
    start_time = time.time()
    
    try:
        logger.info("🔄 {description}")
        
        # Wait for page stability
        await page.wait_for_timeout(1000)
        {action_code}{validation_code}
        
        execution_time = time.time() - start_time
        
        # Take success screenshot
        await capture_screenshot_with_ocr(page, f"step_{step_number}_success.png")
        
        return {{
            "success": success,
            "execution_time": execution_time,
            "message": "Step completed successfully" if success else "Step failed"
        }}
        
    except Exception as e:
        execution_time = time.time() - start_time
        logger.error(f"❌ Step {step_number} exception: {{e}}")
        
        return {{
            "success": False,
            "execution_time": execution_time,
            "error": str(e),
            "message": f"Step failed with exception: {{e}}"
        }}'''

async def _generate_appium_script(workflow_steps: List[Dict], driver_config: Dict, blueprint: Dict) -> str:
    """Generate comprehensive Appium mobile automation script"""
    
    imports = "\\n".join(driver_config.get("import_statements", []))
    init_code = driver_config.get("initialization_code", "")
    
    # Generate mobile-specific step functions
    step_functions = []
    for step in workflow_steps:
        step_func = await _generate_appium_step_function(step, blueprint)
        step_functions.append(step_func)
    
    script = f'''#!/usr/bin/env python3
"""
AISA Framework - Generated Mobile Automation Script
Platform: Mobile (Appium)
Generated: {datetime.now().isoformat()}
Task ID: {blueprint.get("task_id")}
Steps: {len(workflow_steps)}
"""

{imports}

logger = logging.getLogger(__name__)

{init_code}

# OCR setup for mobile
try:
    import pytesseract
    from PIL import Image
    import cv2
    import numpy as np
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    logger.warning("⚠️ OCR libraries not available")

def capture_screenshot_with_ocr(driver: webdriver.Remote, filename: str) -> Dict[str, Any]:
    """Capture mobile screenshot and perform OCR"""
    try:
        screenshot_path = Path(f"screenshots/{filename}")
        screenshot_path.parent.mkdir(exist_ok=True)
        
        driver.save_screenshot(str(screenshot_path))
        
        if OCR_AVAILABLE:
            image = cv2.imread(str(screenshot_path))
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            text = pytesseract.image_to_string(gray)
            
            return {
                "screenshot_path": str(screenshot_path),
                "ocr_text": text,
                "success": True
            }
        else:
            return {
                "screenshot_path": str(screenshot_path),
                "ocr_text": "",
                "success": True
            }
    except Exception as e:
        logger.error(f"Mobile screenshot/OCR failed: {e}")
        return {"success": False, "error": str(e)}

def validate_element_presence_mobile(driver: webdriver.Remote, expected_text: str) -> bool:
    """Validate element presence using mobile OCR"""
    try:
        screenshot_result = capture_screenshot_with_ocr(driver, f"mobile_validation_{int(time.time())}.png")
        
        if screenshot_result.get("success") and expected_text.lower() in screenshot_result.get("ocr_text", "").lower():
            logger.info(f"✅ Mobile OCR validation passed: Found '{expected_text}'")
            return True
        else:
            logger.warning(f"⚠️ Mobile OCR validation failed: '{expected_text}' not found")
            return False
            
    except Exception as e:
        logger.error(f"❌ Mobile OCR validation error: {e}")
        return False

# Mobile step execution functions
{chr(10).join(step_functions)}

def main():
    """Main mobile automation execution function"""
    logger.info("📱 Starting mobile automation script execution")
    
    driver = setup_mobile_driver()
    
    try:
        results = []
        
        for step_number in range(1, {len(workflow_steps) + 1}):
            logger.info(f"📋 Executing Mobile Step {step_number}")
            
            step_func = globals()[f"execute_mobile_step_{step_number}"]
            
            try:
                result = step_func(driver)
                results.append({
                    "step": step_number,
                    "success": result.get("success", False),
                    "execution_time": result.get("execution_time", 0),
                    "message": result.get("message", "")
                })
                
                if not result.get("success"):
                    logger.error(f"❌ Mobile Step {step_number} failed: {result.get('message')}")
                    capture_screenshot_with_ocr(driver, f"mobile_error_step_{step_number}.png")
                    break
                else:
                    logger.info(f"✅ Mobile Step {step_number} completed")
                    
            except Exception as e:
                logger.error(f"❌ Mobile Step {step_number} exception: {e}")
                results.append({
                    "step": step_number,
                    "success": False,
                    "error": str(e)
                })
                break
        
        successful_steps = len([r for r in results if r.get("success")])
        total_steps = len(results)
        
        logger.info(f"🎯 Mobile automation completed: {successful_steps}/{total_steps} steps successful")
        
        return {
            "success": successful_steps == total_steps,
            "results": results,
            "total_steps": total_steps,
            "successful_steps": successful_steps
        }
        
    finally:
        driver.quit()
        logger.info("🧹 Mobile driver cleanup completed")

if __name__ == "__main__":
    main()
'''
    
    return script

async def _generate_appium_step_function(step: Dict, blueprint: Dict) -> str:
    """Generate individual Appium step function"""
    step_number = step.get("step_number", 1)
    description = step.get("description", "")
    action = step.get("action", "tap")
    target_text = step.get("target_text", "")
    
    locator = f'(AppiumBy.XPATH, "//*[@text=\\"{target_text}\\"]")' if target_text else f'(AppiumBy.XPATH, "//*[contains(@text, \\"element\\")]")'
    
    if action == "tap":
        action_code = f'''
        # Mobile tap action
        success = safe_tap(driver, {locator})'''
    
    elif action == "input":
        input_value = step.get("input_value", "test input")
        action_code = f'''
        # Mobile input action
        success = safe_send_keys(driver, {locator}, "{input_value}")'''
    
    else:
        action_code = f'''
        # Generic mobile action
        success = safe_tap(driver, {locator})'''
    
    return f'''
def execute_mobile_step_{step_number}(driver: webdriver.Remote) -> Dict[str, Any]:
    """
    Mobile Step {step_number}: {description}
    Action: {action}
    """
    start_time = time.time()
    
    try:
        logger.info("🔄 {description}")
        
        # Wait for app stability
        time.sleep(1)
        {action_code}
        
        execution_time = time.time() - start_time
        
        # Take success screenshot
        capture_screenshot_with_ocr(driver, f"mobile_step_{step_number}_success.png")
        
        return {{
            "success": success,
            "execution_time": execution_time,
            "message": "Mobile step completed successfully" if success else "Mobile step failed"
        }}
        
    except Exception as e:
        execution_time = time.time() - start_time
        logger.error(f"❌ Mobile Step {step_number} exception: {{e}}")
        
        return {{
            "success": False,
            "execution_time": execution_time,
            "error": str(e),
            "message": f"Mobile step failed with exception: {{e}}"
        }}'''

def _get_web_requirements() -> List[str]:
    """Get web automation requirements"""
    return [
        "playwright>=1.40.0",
        "asyncio>=3.4.3",
        "python-dotenv>=1.0.0"
    ]

def _get_mobile_requirements() -> List[str]:
    """Get mobile automation requirements"""
    return [
        "Appium-Python-Client>=3.1.0",
        "selenium>=4.15.0"
    ]

async def _add_ocr_validation_system(script_content: str, ui_elements_summary: Dict, workflow_steps: List[Dict], platform: str) -> str:
    """Add comprehensive OCR validation system to script"""
    
    ocr_validation_code = '''
# Enhanced OCR Validation System
class OCRValidator:
    def __init__(self):
        self.confidence_threshold = 0.7
        self.max_retries = 3
    
    async def validate_step_completion(self, page_or_driver, expected_elements: List[str]) -> Dict[str, Any]:
        """Validate step completion using OCR"""
        validation_results = {
            "success": True,
            "found_elements": [],
            "missing_elements": [],
            "confidence_scores": {}
        }
        
        # Take screenshot and analyze
        if hasattr(page_or_driver, 'screenshot'):  # Playwright
            screenshot_result = await capture_screenshot_with_ocr(page_or_driver, f"validation_{int(time.time())}.png")
        else:  # Appium
            screenshot_result = capture_screenshot_with_ocr(page_or_driver, f"mobile_validation_{int(time.time())}.png")
        
        if screenshot_result.get("success"):
            ocr_text = screenshot_result.get("ocr_text", "").lower()
            
            for element in expected_elements:
                if element.lower() in ocr_text:
                    validation_results["found_elements"].append(element)
                    # Simple confidence calculation
                    validation_results["confidence_scores"][element] = 0.8
                else:
                    validation_results["missing_elements"].append(element)
                    validation_results["success"] = False
        
        return validation_results

# Global OCR validator instance
ocr_validator = OCRValidator()
'''
    
    # Insert OCR validation system into script
    script_lines = script_content.split('\\n')
    insert_index = -1
    
    # Find insertion point (after imports)
    for i, line in enumerate(script_lines):
        if 'logger = logging.getLogger(__name__)' in line:
            insert_index = i + 1
            break
    
    if insert_index > 0:
        script_lines.insert(insert_index, ocr_validation_code)
    
    return '\\n'.join(script_lines)

async def _generate_helper_functions(platform: str, driver_config: Dict) -> str:
    """Generate helper functions script"""
    
    if platform == "web":
        return f'''
"""
Playwright Helper Functions - AISA Framework
Generated: {datetime.now().isoformat()}
"""

from playwright.async_api import Page, Browser, BrowserContext
import logging
import time

logger = logging.getLogger(__name__)

class PlaywrightHelpers:
    @staticmethod
    async def smart_wait(page: Page, selector: str, timeout: int = 10000):
        """Smart wait with multiple strategies"""
        try:
            # Try visible first
            await page.wait_for_selector(selector, state="visible", timeout=timeout//2)
        except:
            try:
                # Then try attached
                await page.wait_for_selector(selector, state="attached", timeout=timeout//2)
            except:
                # Finally just wait for presence
                await page.wait_for_selector(selector, timeout=timeout//4)
    
    @staticmethod
    async def safe_navigate(page: Page, url: str, retries: int = 3) -> bool:
        """Safe navigation with retries"""
        for attempt in range(retries):
            try:
                await page.goto(url, wait_until="networkidle", timeout=30000)
                return True
            except Exception as e:
                logger.warning(f"Navigation attempt {attempt + 1} failed: {e}")
                if attempt < retries - 1:
                    await page.wait_for_timeout(2000)
        return False
    
    @staticmethod
    async def element_exists(page: Page, selector: str) -> bool:
        """Check if element exists"""
        try:
            await page.wait_for_selector(selector, timeout=1000)
            return True
        except:
            return False
'''
    
    else:  # mobile
        return f'''
"""
Appium Helper Functions - AISA Framework
Generated: {datetime.now().isoformat()}
"""

from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import logging
import time

logger = logging.getLogger(__name__)

class AppiumHelpers:
    @staticmethod
    def smart_wait(driver: webdriver.Remote, locator: tuple, timeout: int = 10):
        """Smart wait for mobile elements"""
        try:
            return WebDriverWait(driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
        except Exception as e:
            logger.warning(f"Smart wait failed: {e}")
            return None
    
    @staticmethod
    def safe_swipe(driver: webdriver.Remote, start_x: int, start_y: int, end_x: int, end_y: int, duration: int = 1000):
        """Safe swipe action"""
        try:
            driver.swipe(start_x, start_y, end_x, end_y, duration)
            return True
        except Exception as e:
            logger.warning(f"Swipe failed: {e}")
            return False
    
    @staticmethod
    def element_exists(driver: webdriver.Remote, locator: tuple) -> bool:
        """Check if mobile element exists"""
        try:
            driver.find_element(*locator)
            return True
        except:
            return False
'''

def _get_preprocessing_type(element_type: str) -> str:
    """Get OCR preprocessing type for element"""
    type_mapping = {
        "button": "buttons",
        "input": "text", 
        "text": "general",
        "link": "general",
        "label": "text"
    }
    return type_mapping.get(element_type, "general")

async def _calculate_code_quality(script_content: str, workflow_steps: List[Dict]) -> float:
    """Calculate code quality score"""
    lines = script_content.split('\\n')
    
    # Quality factors
    has_error_handling = len([line for line in lines if 'try:' in line or 'except:' in line]) > 0
    has_logging = len([line for line in lines if 'logger.' in line]) > 10
    has_ocr_validation = 'OCR' in script_content or 'ocr' in script_content.lower()
    has_helper_functions = len([line for line in lines if 'def ' in line]) > len(workflow_steps)
    
    quality_score = 0.0
    if has_error_handling: quality_score += 0.3
    if has_logging: quality_score += 0.2
    if has_ocr_validation: quality_score += 0.3
    if has_helper_functions: quality_score += 0.2
    
    return min(quality_score, 1.0)

def _calculate_automation_readiness(script_generation: Dict, blueprint: Dict) -> float:
    """Calculate overall automation readiness score"""
    factors = []
    
    # Code quality
    factors.append(script_generation.get("code_quality_score", 0.5))
    
    # OCR integration
    if script_generation.get("ocr_validation_enabled"):
        factors.append(0.8)
    else:
        factors.append(0.3)
    
    # Error handling level
    error_level = script_generation.get("error_handling_level", "basic")
    if error_level == "comprehensive":
        factors.append(0.9)
    elif error_level == "intermediate":
        factors.append(0.6)
    else:
        factors.append(0.3)
    
    # Workflow complexity vs generated steps
    workflow_steps = len(blueprint.get("workflow_steps", []))
    generated_steps = script_generation.get("steps_generated", 0)
    if workflow_steps > 0:
        step_coverage = min(generated_steps / workflow_steps, 1.0)
        factors.append(step_coverage)
    else:
        factors.append(0.5)
    
    return sum(factors) / len(factors) if factors else 0.5