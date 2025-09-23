"""
OCR Processor - AISA Framework
Centralized OCR processing with enhanced image preprocessing and validation
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple, Union

# OCR and image processing imports
try:
    import pytesseract
    from PIL import Image, ImageEnhance, ImageFilter
    import cv2
    import numpy as np
    OCR_DEPENDENCIES_AVAILABLE = True
    print("✅ OCR processing libraries available")
except ImportError:
    OCR_DEPENDENCIES_AVAILABLE = False
    print("⚠️ OCR processing libraries not available")

logger = logging.getLogger(__name__)

class OCRProcessor:
    """
    Enhanced OCR processor with image preprocessing and confidence analysis.
    
    Features:
    - Advanced image preprocessing for better OCR accuracy
    - Multiple OCR engine support (Tesseract with different PSMs)
    - Confidence scoring and validation
    - Element-specific OCR with bounding boxes
    - UI element classification based on OCR results
    """
    
    def __init__(self, tesseract_config: Optional[Dict[str, Any]] = None):
        self.tesseract_config = tesseract_config or {
            "lang": "eng",
            "psm": 6,  # Uniform block of text
            "oem": 3   # Default OCR Engine Mode
        }
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
        # Check OCR availability
        if not OCR_DEPENDENCIES_AVAILABLE:
            self.logger.warning("⚠️ OCR dependencies not available")
            self.available = False
        else:
            try:
                # Test tesseract installation
                pytesseract.get_tesseract_version()
                self.available = True
                self.logger.info("✅ Tesseract OCR engine available")
            except Exception as e:
                self.logger.error(f"❌ Tesseract not available: {str(e)}")
                self.available = False
    
    def preprocess_image(
        self, 
        image: Union[Image.Image, np.ndarray, str, bytes],
        preprocessing_type: str = "general"
    ) -> Image.Image:
        """
        Preprocess image for better OCR accuracy.
        
        Args:
            image: Input image in various formats
            preprocessing_type: Type of preprocessing (general, ui_elements, buttons, text)
            
        Returns:
            Preprocessed PIL Image
        """
        
        if not self.available:
            raise Exception("OCR processor not available - missing dependencies")
        
        try:
            # Convert input to PIL Image
            pil_image = self._convert_to_pil(image)
            
            # Apply preprocessing based on type
            if preprocessing_type == "ui_elements":
                processed = self._preprocess_for_ui_elements(pil_image)
            elif preprocessing_type == "buttons":
                processed = self._preprocess_for_buttons(pil_image)
            elif preprocessing_type == "text":
                processed = self._preprocess_for_text(pil_image)
            else:
                processed = self._preprocess_general(pil_image)
            
            self.logger.debug(f"Image preprocessed for {preprocessing_type}")
            return processed
            
        except Exception as e:
            self.logger.error(f"❌ Image preprocessing failed: {str(e)}")
            return self._convert_to_pil(image)  # Return original if preprocessing fails
    
    def extract_text(
        self,
        image: Union[Image.Image, np.ndarray, str, bytes],
        preprocessing_type: str = "general",
        custom_config: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Extract text from image with confidence scoring.
        
        Args:
            image: Input image
            preprocessing_type: Preprocessing strategy
            custom_config: Custom tesseract configuration
            
        Returns:
            Dictionary with extracted text and metadata
        """
        
        if not self.available:
            return {
                "success": False,
                "error": "OCR processor not available",
                "text": "",
                "confidence": 0.0
            }
        
        try:
            # Preprocess image
            processed_image = self.preprocess_image(image, preprocessing_type)
            
            # Configure tesseract
            config = custom_config or self._build_tesseract_config()
            
            # Extract text with confidence
            text = pytesseract.image_to_string(processed_image, config=config)
            
            # Get detailed data for confidence calculation
            data = pytesseract.image_to_data(
                processed_image, 
                output_type=pytesseract.Output.DICT,
                config=config
            )
            
            # Calculate average confidence
            confidences = [float(conf) for conf in data['conf'] if int(conf) > 0]
            avg_confidence = sum(confidences) / len(confidences) / 100.0 if confidences else 0.0
            
            # Extract word-level details
            words = []
            for i in range(len(data['text'])):
                if data['text'][i].strip():
                    word_info = {
                        "text": data['text'][i],
                        "confidence": float(data['conf'][i]) / 100.0,
                        "bbox": {
                            "x": data['left'][i],
                            "y": data['top'][i],
                            "width": data['width'][i],
                            "height": data['height'][i]
                        },
                        "level": data['level'][i]
                    }
                    words.append(word_info)
            
            result = {
                "success": True,
                "text": text.strip(),
                "confidence": avg_confidence,
                "word_count": len([w for w in words if w["text"].strip()]),
                "words": words,
                "preprocessing_type": preprocessing_type,
                "config_used": config,
                "extracted_at": datetime.now().isoformat()
            }
            
            self.logger.info(f"📝 OCR extracted {result['word_count']} words with {avg_confidence:.1%} confidence")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ OCR text extraction failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "text": "",
                "confidence": 0.0
            }
    
    def find_ui_elements(
        self,
        image: Union[Image.Image, np.ndarray, str, bytes],
        element_types: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Find and classify UI elements using OCR.
        
        Args:
            image: Input image
            element_types: List of element types to look for
            
        Returns:
            List of detected UI elements with classifications
        """
        
        if not self.available:
            return []
        
        element_types = element_types or ["button", "input", "link", "text", "label"]
        
        try:
            # Preprocess for UI element detection
            processed_image = self.preprocess_image(image, "ui_elements")
            
            # Extract detailed OCR data
            ocr_result = self.extract_text(processed_image, "ui_elements")
            
            if not ocr_result["success"]:
                return []
            
            # Classify words as UI elements
            ui_elements = []
            words = ocr_result.get("words", [])
            
            for word in words:
                if word["confidence"] < 0.3:  # Skip low-confidence text
                    continue
                
                element = self._classify_ui_element(word)
                if element:
                    ui_elements.append(element)
            
            # Post-process elements (merge, filter, etc.)
            ui_elements = self._post_process_ui_elements(ui_elements)
            
            self.logger.info(f"🎯 Detected {len(ui_elements)} UI elements")
            return ui_elements
            
        except Exception as e:
            self.logger.error(f"❌ UI element detection failed: {str(e)}")
            return []
    
    def validate_element_presence(
        self,
        image: Union[Image.Image, np.ndarray, str, bytes],
        expected_text: str,
        confidence_threshold: float = 0.7,
        fuzzy_match: bool = True
    ) -> Dict[str, Any]:
        """
        Validate presence of expected element in image.
        
        Args:
            image: Input image
            expected_text: Expected text content
            confidence_threshold: Minimum confidence for validation
            fuzzy_match: Allow fuzzy string matching
            
        Returns:
            Validation result with confidence and position
        """
        
        if not self.available:
            return {
                "found": False,
                "confidence": 0.0,
                "error": "OCR processor not available"
            }
        
        try:
            # Extract text from image
            ocr_result = self.extract_text(image, "general")
            
            if not ocr_result["success"]:
                return {
                    "found": False,
                    "confidence": 0.0,
                    "error": ocr_result.get("error", "OCR extraction failed")
                }
            
            full_text = ocr_result["text"].lower()
            expected_text_lower = expected_text.lower()
            
            # Direct match
            if expected_text_lower in full_text:
                # Find word-level match for position and confidence
                matching_words = [
                    word for word in ocr_result["words"]
                    if expected_text_lower in word["text"].lower()
                ]
                
                if matching_words:
                    best_match = max(matching_words, key=lambda w: w["confidence"])
                    return {
                        "found": True,
                        "confidence": best_match["confidence"],
                        "match_type": "direct",
                        "position": best_match["bbox"],
                        "matched_text": best_match["text"]
                    }
            
            # Fuzzy matching if enabled
            if fuzzy_match:
                fuzzy_result = self._fuzzy_text_match(expected_text_lower, ocr_result["words"])
                if fuzzy_result["confidence"] >= confidence_threshold:
                    return {
                        "found": True,
                        "confidence": fuzzy_result["confidence"],
                        "match_type": "fuzzy",
                        "position": fuzzy_result["position"],
                        "matched_text": fuzzy_result["matched_text"],
                        "similarity_score": fuzzy_result["similarity"]
                    }
            
            return {
                "found": False,
                "confidence": 0.0,
                "match_type": "none",
                "full_text_extracted": full_text[:200]  # First 200 chars for debugging
            }
            
        except Exception as e:
            self.logger.error(f"❌ Element validation failed: {str(e)}")
            return {
                "found": False,
                "confidence": 0.0,
                "error": str(e)
            }
    
    def batch_process_images(
        self,
        images: List[Union[Image.Image, str, bytes]],
        processing_config: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Process multiple images in batch with consistent configuration.
        
        Args:
            images: List of images to process
            processing_config: Configuration for batch processing
            
        Returns:
            List of OCR results for each image
        """
        
        if not self.available:
            return [{"success": False, "error": "OCR processor not available"} for _ in images]
        
        config = processing_config or {
            "preprocessing_type": "general",
            "extract_ui_elements": False,
            "confidence_threshold": 0.3
        }
        
        results = []
        
        for i, image in enumerate(images):
            try:
                self.logger.info(f"🔄 Processing image {i+1}/{len(images)}")
                
                # Extract text
                ocr_result = self.extract_text(
                    image, 
                    config.get("preprocessing_type", "general")
                )
                
                # Add UI elements if requested
                if config.get("extract_ui_elements", False):
                    ui_elements = self.find_ui_elements(image)
                    ocr_result["ui_elements"] = ui_elements
                
                # Add image index
                ocr_result["image_index"] = i
                results.append(ocr_result)
                
            except Exception as e:
                self.logger.error(f"❌ Batch processing failed for image {i}: {str(e)}")
                results.append({
                    "success": False,
                    "error": str(e),
                    "image_index": i
                })
        
        successful_results = len([r for r in results if r.get("success")])
        self.logger.info(f"✅ Batch processing completed: {successful_results}/{len(images)} successful")
        
        return results
    
    # Private helper methods
    
    def _convert_to_pil(self, image: Union[Image.Image, np.ndarray, str, bytes]) -> Image.Image:
        """Convert various image formats to PIL Image"""
        
        if isinstance(image, Image.Image):
            return image
        elif isinstance(image, np.ndarray):
            return Image.fromarray(image)
        elif isinstance(image, str):
            return Image.open(image)
        elif isinstance(image, bytes):
            import io
            return Image.open(io.BytesIO(image))
        else:
            raise ValueError(f"Unsupported image type: {type(image)}")
    
    def _preprocess_general(self, image: Image.Image) -> Image.Image:
        """General purpose image preprocessing"""
        
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.5)
        
        # Enhance sharpness
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(1.2)
        
        return image
    
    def _preprocess_for_ui_elements(self, image: Image.Image) -> Image.Image:
        """Preprocessing optimized for UI element detection"""
        
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # Convert to numpy for OpenCV processing
        img_array = np.array(image)
        
        # Apply bilateral filter to reduce noise while preserving edges
        filtered = cv2.bilateralFilter(img_array, 9, 75, 75)
        
        # Enhance contrast using CLAHE
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(filtered)
        
        # Convert back to PIL
        return Image.fromarray(enhanced)
    
    def _preprocess_for_buttons(self, image: Image.Image) -> Image.Image:
        """Preprocessing optimized for button text detection"""
        
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # High contrast enhancement for button text
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(2.0)
        
        # Apply unsharp mask for better text clarity
        image = image.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=3))
        
        return image
    
    def _preprocess_for_text(self, image: Image.Image) -> Image.Image:
        """Preprocessing optimized for regular text content"""
        
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # Moderate contrast enhancement
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.3)
        
        # Slight sharpening
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(1.1)
        
        return image
    
    def _build_tesseract_config(self) -> str:
        """Build tesseract configuration string"""
        
        config_parts = []
        
        if "lang" in self.tesseract_config:
            config_parts.append(f"-l {self.tesseract_config['lang']}")
        
        if "psm" in self.tesseract_config:
            config_parts.append(f"--psm {self.tesseract_config['psm']}")
        
        if "oem" in self.tesseract_config:
            config_parts.append(f"--oem {self.tesseract_config['oem']}")
        
        # Add additional config options
        config_parts.extend([
            "-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 ",
            "-c preserve_interword_spaces=1"
        ])
        
        return " ".join(config_parts)
    
    def _classify_ui_element(self, word: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Classify a word as a UI element type"""
        
        text = word["text"].lower().strip()
        bbox = word["bbox"]
        
        if not text or len(text) < 2:
            return None
        
        # Classification rules
        element_type = "text"  # Default
        
        # Button indicators
        button_keywords = ["button", "btn", "click", "submit", "ok", "cancel", "apply", "save", "delete", "edit", "add", "remove"]
        if any(keyword in text for keyword in button_keywords):
            element_type = "button"
        
        # Input field indicators
        input_keywords = ["input", "field", "enter", "type", "search", "password", "email", "name"]
        if any(keyword in text for keyword in input_keywords) or len(text) > 20:
            element_type = "input"
        
        # Link indicators
        if "http" in text or "www" in text or text.endswith(".com"):
            element_type = "link"
        
        # Label indicators (usually short, descriptive text)
        if len(text) < 15 and ":" in text:
            element_type = "label"
        
        return {
            "element_id": f"elem_{hash(text + str(bbox['x']) + str(bbox['y']))}",
            "element_type": element_type,
            "text": word["text"],
            "confidence": word["confidence"],
            "coordinates": bbox,
            "selector": self._generate_selector(element_type, word["text"], bbox),
            "automation_ready": word["confidence"] > 0.6
        }
    
    def _generate_selector(self, element_type: str, text: str, bbox: Dict[str, int]) -> str:
        """Generate CSS/XPath selector for UI element"""
        
        # Clean text for selector
        clean_text = text.replace('"', '\\"').replace("'", "\\'")
        
        if element_type == "button":
            return f"button:contains('{clean_text}')"
        elif element_type == "input":
            return f"input[placeholder*='{clean_text}'], input[value*='{clean_text}']"
        elif element_type == "link":
            return f"a:contains('{clean_text}')"
        else:
            return f"//*[contains(text(), '{clean_text}')]"
    
    def _post_process_ui_elements(self, elements: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Post-process UI elements to merge and filter"""
        
        # Remove duplicates based on position and text similarity
        unique_elements = []
        
        for element in elements:
            is_duplicate = False
            
            for existing in unique_elements:
                # Check if elements are close in position and have similar text
                x_diff = abs(element["coordinates"]["x"] - existing["coordinates"]["x"])
                y_diff = abs(element["coordinates"]["y"] - existing["coordinates"]["y"])
                
                if x_diff < 20 and y_diff < 20:
                    # Similar position, check text similarity
                    text_similarity = self._calculate_text_similarity(
                        element["text"], existing["text"]
                    )
                    if text_similarity > 0.8:
                        is_duplicate = True
                        break
            
            if not is_duplicate:
                unique_elements.append(element)
        
        return unique_elements
    
    def _fuzzy_text_match(self, target_text: str, words: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Perform fuzzy text matching"""
        
        best_match = {
            "confidence": 0.0,
            "similarity": 0.0,
            "position": {},
            "matched_text": ""
        }
        
        for word in words:
            word_text = word["text"].lower()
            similarity = self._calculate_text_similarity(target_text, word_text)
            
            if similarity > best_match["similarity"]:
                best_match = {
                    "confidence": word["confidence"] * similarity,  # Weighted by similarity
                    "similarity": similarity,
                    "position": word["bbox"],
                    "matched_text": word["text"]
                }
        
        return best_match
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity using simple ratio"""
        
        try:
            # Simple character-based similarity
            if not text1 or not text2:
                return 0.0
            
            # Convert to lowercase for comparison
            t1, t2 = text1.lower(), text2.lower()
            
            # Exact match
            if t1 == t2:
                return 1.0
            
            # Substring match
            if t1 in t2 or t2 in t1:
                shorter = min(len(t1), len(t2))
                longer = max(len(t1), len(t2))
                return shorter / longer
            
            # Character overlap ratio
            common_chars = set(t1) & set(t2)
            total_chars = set(t1) | set(t2)
            
            if not total_chars:
                return 0.0
            
            return len(common_chars) / len(total_chars)
            
        except Exception:
            return 0.0

# Global OCR processor instance
_ocr_processor: Optional[OCRProcessor] = None

def get_ocr_processor(config: Optional[Dict[str, Any]] = None) -> OCRProcessor:
    """Get global OCR processor instance"""
    
    global _ocr_processor
    if _ocr_processor is None:
        _ocr_processor = OCRProcessor(config)
    
    return _ocr_processor

if __name__ == "__main__":
    # Test OCR processor
    print("🧪 Testing OCR Processor...")
    
    processor = OCRProcessor()
    
    if processor.available:
        print("✅ OCR processor available")
        
        # Create test image
        from PIL import Image, ImageDraw, ImageFont
        
        # Create sample image with text
        img = Image.new('RGB', (400, 200), color='white')
        draw = ImageDraw.Draw(img)
        
        try:
            # Try to use default font
            font = ImageFont.load_default()
        except:
            font = None
        
        draw.text((20, 50), "Login Button", fill='black', font=font)
        draw.text((20, 100), "Username Input Field", fill='black', font=font)
        draw.text((20, 150), "Submit Form", fill='black', font=font)
        
        # Test OCR extraction
        result = processor.extract_text(img)
        print(f"✅ OCR extraction: {result['success']}")
        print(f"   Text: {result['text'][:50]}...")
        print(f"   Confidence: {result['confidence']:.1%}")
        
        # Test UI element detection
        elements = processor.find_ui_elements(img)
        print(f"✅ UI elements found: {len(elements)}")
        
        # Test element validation
        validation = processor.validate_element_presence(img, "Login")
        print(f"✅ Element validation: {validation['found']}")
        
    else:
        print("⚠️ OCR processor not available - install pytesseract, PIL, opencv-python")
    
    print("🎉 OCR Processor testing completed!")