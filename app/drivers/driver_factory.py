"""
Automation Driver Factory - AISA Framework  
Centralized driver selection and configuration management
"""

import logging
from typing import Dict, Any, Optional, Union
from datetime import datetime
from pathlib import Path

# Import drivers with fallbacks
try:
    from app.drivers.playwright_driver import WebAutomationDriver, get_web_driver
    WEB_DRIVER_AVAILABLE = True
except ImportError:
    WEB_DRIVER_AVAILABLE = False
    print("⚠️ Web automation driver not available")

try:
    from app.drivers.appium_driver import MobileAutomationDriver, get_mobile_driver
    MOBILE_DRIVER_AVAILABLE = True
except ImportError:
    MOBILE_DRIVER_AVAILABLE = False
    print("⚠️ Mobile automation driver not available")

# Configuration imports
try:
    from app.config.settings import get_settings
    settings = get_settings()
    SETTINGS_AVAILABLE = True
except ImportError:
    SETTINGS_AVAILABLE = False
    print("⚠️ Settings not available, using defaults")

logger = logging.getLogger(__name__)

class DriverFactory:
    """
    Factory class for creating and managing automation drivers.
    
    Handles driver selection, configuration, and lifecycle management
    for both web and mobile automation platforms.
    """
    
    def __init__(self):
        self.active_drivers: Dict[str, Any] = {}
        self.driver_configs: Dict[str, Dict[str, Any]] = {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
        # Load default configurations
        self._load_default_configs()
    
    def _load_default_configs(self) -> None:
        """Load default driver configurations"""
        
        # Web driver configuration
        if SETTINGS_AVAILABLE:
            self.driver_configs["web"] = {
                "browser_type": settings.playwright_browser,
                "headless": settings.playwright_headless,
                "stealth_mode": settings.playwright_stealth_mode,
                "timeout": settings.playwright_timeout,
                "viewport": settings.playwright_viewport,
                "additional_args": [
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage"
                ] if not settings.playwright_headless else []
            }
            
            # Mobile driver configuration  
            self.driver_configs["mobile"] = {
                "platform_name": settings.appium_platform_name,
                "automation_name": settings.appium_automation_name,
                "server_host": settings.appium_server_host,
                "server_port": settings.appium_server_port,
                "timeout": settings.appium_timeout,
                "server_url": settings.appium_server_url
            }
        else:
            # Fallback configurations
            self.driver_configs["web"] = {
                "browser_type": "chromium",
                "headless": False,
                "stealth_mode": True,
                "timeout": 30000,
                "viewport": {"width": 1280, "height": 800}
            }
            
            self.driver_configs["mobile"] = {
                "platform_name": "Android",
                "automation_name": "UiAutomator2",
                "server_host": "127.0.0.1",
                "server_port": 4723,
                "timeout": 30,
                "server_url": "http://127.0.0.1:4723"
            }
    
    async def create_driver(self, platform: str, custom_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Create automation driver for specified platform.
        
        Args:
            platform: Target platform ('web' or 'mobile')
            custom_config: Optional custom configuration overrides
            
        Returns:
            Dictionary containing driver instance and initialization result
        """
        
        self.logger.info(f"🚀 Creating {platform} automation driver...")
        
        # Validate platform
        if platform not in ["web", "mobile"]:
            return {
                "success": False,
                "error": f"Unsupported platform: {platform}",
                "supported_platforms": ["web", "mobile"]
            }
        
        try:
            if platform == "web":
                return await self._create_web_driver(custom_config)
            elif platform == "mobile":
                return await self._create_mobile_driver(custom_config)
                
        except Exception as e:
            self.logger.error(f"❌ Driver creation failed for {platform}: {str(e)}")
            return {
                "success": False,
                "platform": platform,
                "error": str(e),
                "created_at": datetime.now().isoformat()
            }
    
    async def _create_web_driver(self, custom_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create web automation driver with Playwright"""
        
        if not WEB_DRIVER_AVAILABLE:
            return {
                "success": False,
                "platform": "web",
                "error": "Web automation driver not available",
                "requirements": ["playwright>=1.40.0"]
            }
        
        try:
            # Get configuration
            config = self.driver_configs["web"].copy()
            if custom_config:
                config.update(custom_config)
            
            # Create driver instance
            driver = WebAutomationDriver()
            
            # Initialize browser
            init_result = await driver.initialize_browser(
                browser_type=config["browser_type"],
                headless=config["headless"],
                viewport=config["viewport"]
            )
            
            if init_result["success"]:
                # Store active driver
                driver_id = f"web_{int(datetime.now().timestamp())}"
                self.active_drivers[driver_id] = {
                    "driver": driver,
                    "platform": "web",
                    "config": config,
                    "created_at": datetime.now().isoformat()
                }
                
                self.logger.info("✅ Web driver created and initialized successfully")
                
                return {
                    "success": True,
                    "platform": "web",
                    "driver": driver,
                    "driver_id": driver_id,
                    "configuration": config,
                    "capabilities": driver.get_capabilities(),
                    "created_at": datetime.now().isoformat()
                }
            else:
                return {
                    "success": False,
                    "platform": "web",
                    "error": init_result.get("error", "Browser initialization failed"),
                    "configuration": config
                }
                
        except Exception as e:
            self.logger.error(f"❌ Web driver creation failed: {str(e)}")
            return {
                "success": False,
                "platform": "web",
                "error": str(e)
            }
    
    async def _create_mobile_driver(self, custom_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create mobile automation driver with Appium"""
        
        if not MOBILE_DRIVER_AVAILABLE:
            return {
                "success": False,
                "platform": "mobile",
                "error": "Mobile automation driver not available",
                "requirements": ["Appium-Python-Client>=3.1.0"]
            }
        
        try:
            # Get configuration
            config = self.driver_configs["mobile"].copy()
            if custom_config:
                config.update(custom_config)
            
            # Create driver instance
            driver = MobileAutomationDriver()
            
            # Prepare device capabilities
            device_capabilities = {
                "platformName": config["platform_name"],
                "automationName": config["automation_name"],
                "deviceName": config.get("device_name", "TestDevice"),
                "noReset": config.get("no_reset", True),
                "newCommandTimeout": config["timeout"]
            }
            
            # Add custom capabilities if provided
            if custom_config and "device_capabilities" in custom_config:
                device_capabilities.update(custom_config["device_capabilities"])
            
            # Initialize driver
            init_result = driver.initialize_driver(device_capabilities)
            
            if init_result["success"]:
                # Store active driver
                driver_id = f"mobile_{int(datetime.now().timestamp())}"
                self.active_drivers[driver_id] = {
                    "driver": driver,
                    "platform": "mobile",
                    "config": config,
                    "device_capabilities": device_capabilities,
                    "created_at": datetime.now().isoformat()
                }
                
                self.logger.info("✅ Mobile driver created and initialized successfully")
                
                return {
                    "success": True,
                    "platform": "mobile",
                    "driver": driver,
                    "driver_id": driver_id,
                    "configuration": config,
                    "device_capabilities": device_capabilities,
                    "capabilities": driver.get_capabilities(),
                    "created_at": datetime.now().isoformat()
                }
            else:
                return {
                    "success": False,
                    "platform": "mobile", 
                    "error": init_result.get("error", "Mobile driver initialization failed"),
                    "configuration": config,
                    "device_capabilities": device_capabilities
                }
                
        except Exception as e:
            self.logger.error(f"❌ Mobile driver creation failed: {str(e)}")
            return {
                "success": False,
                "platform": "mobile",
                "error": str(e)
            }
    
    def get_driver_config(self, platform: str) -> Dict[str, Any]:
        """Get current configuration for specified platform"""
        return self.driver_configs.get(platform, {})
    
    def update_driver_config(self, platform: str, config_updates: Dict[str, Any]) -> bool:
        """Update configuration for specified platform"""
        if platform in self.driver_configs:
            self.driver_configs[platform].update(config_updates)
            self.logger.info(f"✅ Updated {platform} driver configuration")
            return True
        return False
    
    def get_active_drivers(self) -> Dict[str, Dict[str, Any]]:
        """Get information about all active drivers"""
        active_info = {}
        for driver_id, driver_info in self.active_drivers.items():
            active_info[driver_id] = {
                "platform": driver_info["platform"],
                "created_at": driver_info["created_at"],
                "config": driver_info["config"]
            }
        return active_info
    
    async def cleanup_driver(self, driver_id: str) -> Dict[str, Any]:
        """Cleanup specific driver"""
        if driver_id not in self.active_drivers:
            return {
                "success": False,
                "error": f"Driver {driver_id} not found"
            }
        
        try:
            driver_info = self.active_drivers[driver_id]
            driver = driver_info["driver"]
            platform = driver_info["platform"]
            
            # Platform-specific cleanup
            if platform == "web":
                cleanup_result = await driver.close_browser()
            elif platform == "mobile":
                cleanup_result = driver.close_driver()
            else:
                cleanup_result = {"success": True}
            
            # Remove from active drivers
            del self.active_drivers[driver_id]
            
            self.logger.info(f"✅ Driver {driver_id} cleaned up successfully")
            
            return {
                "success": True,
                "driver_id": driver_id,
                "platform": platform,
                "cleanup_result": cleanup_result,
                "cleaned_up_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"❌ Driver cleanup failed for {driver_id}: {str(e)}")
            return {
                "success": False,
                "driver_id": driver_id,
                "error": str(e)
            }
    
    async def cleanup_all_drivers(self) -> Dict[str, Any]:
        """Cleanup all active drivers"""
        cleanup_results = {}
        
        for driver_id in list(self.active_drivers.keys()):
            cleanup_results[driver_id] = await self.cleanup_driver(driver_id)
        
        self.logger.info(f"✅ Cleaned up {len(cleanup_results)} drivers")
        
        return {
            "success": True,
            "drivers_cleaned": len(cleanup_results),
            "cleanup_results": cleanup_results,
            "cleaned_up_at": datetime.now().isoformat()
        }
    
    def get_system_capabilities(self) -> Dict[str, Any]:
        """Get system-wide driver capabilities"""
        return {
            "supported_platforms": ["web", "mobile"],
            "driver_availability": {
                "web": WEB_DRIVER_AVAILABLE,
                "mobile": MOBILE_DRIVER_AVAILABLE
            },
            "web_capabilities": {
                "available": WEB_DRIVER_AVAILABLE,
                "supported_browsers": ["chromium", "firefox", "webkit"] if WEB_DRIVER_AVAILABLE else [],
                "stealth_mode": True,
                "screenshot_support": True,
                "javascript_execution": True
            },
            "mobile_capabilities": {
                "available": MOBILE_DRIVER_AVAILABLE,
                "supported_platforms": ["Android", "iOS"] if MOBILE_DRIVER_AVAILABLE else [],
                "gesture_support": True,
                "screenshot_support": True,
                "app_automation": True
            },
            "configurations": self.driver_configs,
            "active_drivers_count": len(self.active_drivers)
        }

# Global factory instance
_driver_factory: Optional[DriverFactory] = None

def get_driver_factory() -> DriverFactory:
    """Get global driver factory instance"""
    global _driver_factory
    if _driver_factory is None:
        _driver_factory = DriverFactory()
    return _driver_factory

# Convenience functions
async def create_web_driver(custom_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Convenience function to create web driver"""
    factory = get_driver_factory()
    return await factory.create_driver("web", custom_config)

async def create_mobile_driver(custom_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Convenience function to create mobile driver"""
    factory = get_driver_factory()
    return await factory.create_driver("mobile", custom_config)

if __name__ == "__main__":
    # Test driver factory
    async def test_driver_factory():
        print("🧪 Testing Driver Factory...")
        
        factory = DriverFactory()
        
        # Test system capabilities
        capabilities = factory.get_system_capabilities()
        print(f"✅ System capabilities:")
        print(f"   Web driver available: {capabilities['driver_availability']['web']}")
        print(f"   Mobile driver available: {capabilities['driver_availability']['mobile']}")
        
        # Test web driver creation (if available)
        if capabilities['driver_availability']['web']:
            web_result = await factory.create_driver("web")
            print(f"✅ Web driver creation: {web_result['success']}")
            
            if web_result['success']:
                driver_id = web_result['driver_id']
                cleanup_result = await factory.cleanup_driver(driver_id)
                print(f"✅ Web driver cleanup: {cleanup_result['success']}")
        
        # Test mobile driver creation (if available)  
        if capabilities['driver_availability']['mobile']:
            mobile_result = await factory.create_driver("mobile")
            print(f"✅ Mobile driver creation: {mobile_result['success']}")
            
            if mobile_result['success']:
                driver_id = mobile_result['driver_id']
                cleanup_result = await factory.cleanup_driver(driver_id)
                print(f"✅ Mobile driver cleanup: {cleanup_result['success']}")
        
        print("🎉 Driver Factory testing completed!")
    
    import asyncio
    asyncio.run(test_driver_factory())