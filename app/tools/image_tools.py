"""
Image Tools - AISA Framework
Image processing and computer vision tools for UI detection and analysis
"""

import io
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Union, Tuple

# Image processing imports
try:
    from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
    import cv2
    import numpy as np
    IMAGE_PROCESSING_AVAILABLE = True
except ImportError:
    IMAGE_PROCESSING_AVAILABLE = False
    print("⚠️ Image processing libraries not available")

# OCR imports
try:
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    print("⚠️ OCR not available")

logger = logging.getLogger(__name__)

class ImageProcessor:
    """
    Advanced image processing for UI element detection and analysis.
    
    Features:
    - Image enhancement and preprocessing
    - UI element detection and classification
    - Text extraction from images
    - Screenshot analysis
    - Element boundary detection
    - Color and contrast analysis
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
        if not IMAGE_PROCESSING_AVAILABLE:
            self.logger.warning("⚠️ Image processing not available - missing dependencies")
            self.available = False
        else:
            self.available = True
            self.logger.info("✅ Image processor initialized")
    
    def enhance_image_for_ocr(
        self,
        image_input: Union[Image.Image, bytes, str, Path],
        enhancement_type: str = "general"
    ) -> Dict[str, Any]:
        """
        Enhance image quality for better OCR results.
        
        Args:
            image_input: Image as PIL Image, bytes, or file path
            enhancement_type: Type of enhancement (general, ui_elements, text, buttons)
            
        Returns:
            Dictionary with enhanced image and metadata
        """
        
        if not self.available:
            return {
                "success": False,
                "error": "Image processing not available",
                "enhanced_image": None
            }
        
        try:
            # Load image
            image = self._load_image(image_input)
            
            if enhancement_type == "ui_elements":
                enhanced = self._enhance_for_ui_detection(image)
            elif enhancement_type == "text":
                enhanced = self._enhance_for_text_extraction(image)
            elif enhancement_type == "buttons":
                enhanced = self._enhance_for_button_detection(image)
            else:
                enhanced = self._enhance_general(image)
            
            # Calculate enhancement metrics
            original_array = np.array(image)
            enhanced_array = np.array(enhanced)
            
            metrics = {
                "contrast_improvement": self._calculate_contrast_improvement(original_array, enhanced_array),
                "sharpness_improvement": self._calculate_sharpness_improvement(original_array, enhanced_array),
                "noise_reduction": self._calculate_noise_reduction(original_array, enhanced_array)
            }
            
            result = {
                "success": True,
                "enhanced_image": enhanced,
                "original_size": image.size,
                "enhanced_size": enhanced.size,
                "enhancement_type": enhancement_type,
                "improvement_metrics": metrics,
                "processed_at": datetime.now().isoformat()
            }
            
            self.logger.info(f"✅ Image enhanced for {enhancement_type}: {enhanced.size}")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Image enhancement failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "enhanced_image": None
            }
    
    def detect_ui_elements(
        self,
        image_input: Union[Image.Image, bytes, str, Path],
        detection_types: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Detect UI elements in screenshot or image.
        
        Args:
            image_input: Image to analyze
            detection_types: Types of elements to detect (buttons, inputs, text, etc.)
            
        Returns:
            Dictionary with detected elements and their properties
        """
        
        if not self.available:
            return {
                "success": False,
                "error": "Image processing not available",
                "elements": []
            }
        
        try:
            # Load and enhance image
            image = self._load_image(image_input)
            enhanced = self._enhance_for_ui_detection(image)
            
            detection_types = detection_types or ["buttons", "inputs", "text", "links"]
            detected_elements = []
            
            # Convert to different formats for analysis
            gray = cv2.cvtColor(np.array(enhanced), cv2.COLOR_RGB2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            
            # Detect different element types
            for element_type in detection_types:
                if element_type == "buttons":
                    buttons = self._detect_buttons(enhanced, gray, edges)
                    detected_elements.extend(buttons)
                elif element_type == "inputs":
                    inputs = self._detect_input_fields(enhanced, gray, edges)
                    detected_elements.extend(inputs)
                elif element_type == "text":
                    text_elements = self._detect_text_regions(enhanced, gray)
                    detected_elements.extend(text_elements)
                elif element_type == "links":
                    links = self._detect_links(enhanced, gray)
                    detected_elements.extend(links)
            
            # Post-process elements (remove duplicates, merge overlapping)
            processed_elements = self._post_process_elements(detected_elements)
            
            result = {
                "success": True,
                "elements": processed_elements,
                "total_elements": len(processed_elements),
                "image_size": enhanced.size,
                "detection_types": detection_types,
                "detected_at": datetime.now().isoformat()
            }
            
            self.logger.info(f"✅ UI elements detected: {len(processed_elements)} elements")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ UI element detection failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "elements": []
            }
    
    def extract_text_from_image(
        self,
        image_input: Union[Image.Image, bytes, str, Path],
        ocr_config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Extract text from image using OCR.
        
        Args:
            image_input: Image to process
            ocr_config: OCR configuration options
            
        Returns:
            Dictionary with extracted text and confidence data
        """
        
        if not self.available or not OCR_AVAILABLE:
            return {
                "success": False,
                "error": "Image processing or OCR not available",
                "text": "",
                "words": []
            }
        
        try:
            # Load and enhance image
            image = self._load_image(image_input)
            enhanced = self._enhance_for_text_extraction(image)
            
            # OCR configuration
            ocr_config = ocr_config or {
                "lang": "eng",
                "psm": 6,
                "oem": 3
            }
            
            config_str = f"-l {ocr_config['lang']} --psm {ocr_config['psm']} --oem {ocr_config['oem']}"
            
            # Extract text
            text = pytesseract.image_to_string(enhanced, config=config_str)
            
            # Get detailed word data
            data = pytesseract.image_to_data(
                enhanced,
                output_type=pytesseract.Output.DICT,
                config=config_str
            )
            
            # Process word data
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
            
            # Calculate overall confidence
            confidences = [word["confidence"] for word in words if word["confidence"] > 0]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
            
            result = {
                "success": True,
                "text": text.strip(),
                "words": words,
                "word_count": len(words),
                "average_confidence": avg_confidence,
                "image_size": enhanced.size,
                "ocr_config": ocr_config,
                "extracted_at": datetime.now().isoformat()
            }
            
            self.logger.info(f"✅ Text extracted: {len(words)} words, {avg_confidence:.1%} confidence")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Text extraction failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "text": "",
                "words": []
            }
    
    def analyze_screenshot_layout(
        self,
        image_input: Union[Image.Image, bytes, str, Path]
    ) -> Dict[str, Any]:
        """
        Analyze screenshot layout and structure.
        
        Args:
            image_input: Screenshot image to analyze
            
        Returns:
            Dictionary with layout analysis
        """
        
        if not self.available:
            return {
                "success": False,
                "error": "Image processing not available"
            }
        
        try:
            # Load image
            image = self._load_image(image_input)
            
            # Convert to different formats for analysis
            gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
            
            # Analyze layout structure
            layout_analysis = {
                "image_dimensions": {"width": image.width, "height": image.height},
                "color_analysis": self._analyze_colors(image),
                "layout_regions": self._detect_layout_regions(gray),
                "text_density": self._calculate_text_density(image),
                "ui_complexity": self._calculate_ui_complexity(gray),
                "mobile_indicators": self._detect_mobile_indicators(image),
                "web_indicators": self._detect_web_indicators(image)
            }
            
            # Determine likely platform
            platform_score = self._calculate_platform_scores(layout_analysis)
            layout_analysis["platform_detection"] = platform_score
            
            result = {
                "success": True,
                "layout_analysis": layout_analysis,
                "analyzed_at": datetime.now().isoformat()
            }
            
            self.logger.info(f"✅ Screenshot layout analyzed: {image.size}, complexity: {layout_analysis['ui_complexity']}")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Screenshot analysis failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_element_highlight_image(
        self,
        image_input: Union[Image.Image, bytes, str, Path],
        elements: List[Dict[str, Any]],
        output_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create image with detected elements highlighted.
        
        Args:
            image_input: Original image
            elements: List of detected elements with bounding boxes
            output_path: Optional path to save highlighted image
            
        Returns:
            Dictionary with highlighted image
        """
        
        if not self.available:
            return {
                "success": False,
                "error": "Image processing not available",
                "highlighted_image": None
            }
        
        try:
            # Load image
            image = self._load_image(image_input)
            highlighted = image.copy()
            
            # Create drawing context
            draw = ImageDraw.Draw(highlighted)
            
            # Color scheme for different element types
            colors = {
                "button": "red",
                "input": "blue",
                "text": "green",
                "link": "purple",
                "unknown": "orange"
            }
            
            # Draw highlights
            for i, element in enumerate(elements):
                bbox = element.get("bbox", {})
                element_type = element.get("type", "unknown")
                
                if bbox:
                    x, y = bbox.get("x", 0), bbox.get("y", 0)
                    w, h = bbox.get("width", 0), bbox.get("height", 0)
                    
                    # Draw rectangle
                    color = colors.get(element_type, "orange")
                    draw.rectangle([x, y, x+w, y+h], outline=color, width=3)
                    
                    # Add label
                    label = f"{i+1}: {element_type}"
                    draw.text((x, y-20), label, fill=color)
            
            # Save if path provided
            if output_path:
                highlighted.save(output_path)
            
            result = {
                "success": True,
                "highlighted_image": highlighted,
                "elements_highlighted": len(elements),
                "output_path": output_path,
                "created_at": datetime.now().isoformat()
            }
            
            self.logger.info(f"✅ Element highlights created: {len(elements)} elements")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Element highlighting failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "highlighted_image": None
            }
    
    # Private helper methods
    
    def _load_image(self, image_input: Union[Image.Image, bytes, str, Path]) -> Image.Image:
        """Load image from various input types"""
        
        if isinstance(image_input, Image.Image):
            return image_input
        elif isinstance(image_input, bytes):
            return Image.open(io.BytesIO(image_input))
        elif isinstance(image_input, (str, Path)):
            return Image.open(image_input)
        else:
            raise ValueError(f"Unsupported image input type: {type(image_input)}")
    
    def _enhance_general(self, image: Image.Image) -> Image.Image:
        """General image enhancement"""
        
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.2)
        
        # Enhance sharpness
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(1.1)
        
        return image
    
    def _enhance_for_ui_detection(self, image: Image.Image) -> Image.Image:
        """Enhance image for UI element detection"""
        
        # Convert to RGB
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Convert to numpy for OpenCV processing
        img_array = np.array(image)
        
        # Apply bilateral filter for noise reduction while preserving edges
        filtered = cv2.bilateralFilter(img_array, 9, 75, 75)
        
        # Enhance contrast using CLAHE
        lab = cv2.cvtColor(filtered, cv2.COLOR_RGB2LAB)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        lab[:,:,0] = clahe.apply(lab[:,:,0])
        enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        
        return Image.fromarray(enhanced)
    
    def _enhance_for_text_extraction(self, image: Image.Image) -> Image.Image:
        """Enhance image for text extraction"""
        
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.5)
        
        # Apply unsharp mask
        image = image.filter(ImageFilter.UnsharpMask(radius=1, percent=150, threshold=3))
        
        return image
    
    def _enhance_for_button_detection(self, image: Image.Image) -> Image.Image:
        """Enhance image for button detection"""
        
        # High contrast enhancement
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.8)
        
        # Edge enhancement
        image = image.filter(ImageFilter.EDGE_ENHANCE_MORE)
        
        return image
    
    def _detect_buttons(self, image: Image.Image, gray: np.ndarray, edges: np.ndarray) -> List[Dict[str, Any]]:
        """Detect button elements in image"""
        
        buttons = []
        
        # Find contours (potential button boundaries)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            # Calculate contour properties
            area = cv2.contourArea(contour)
            if area < 100 or area > 10000:  # Filter by reasonable button sizes
                continue
            
            # Get bounding rectangle
            x, y, w, h = cv2.boundingRect(contour)
            
            # Check aspect ratio (buttons are usually not too narrow or too wide)
            aspect_ratio = w / h if h > 0 else 0
            if aspect_ratio < 0.5 or aspect_ratio > 5.0:
                continue
            
            # Extract region for text analysis
            region = gray[y:y+h, x:x+w]
            
            # Check if region might contain text
            has_text = self._region_has_text(region)
            
            button = {
                "type": "button",
                "bbox": {"x": int(x), "y": int(y), "width": int(w), "height": int(h)},
                "area": int(area),
                "aspect_ratio": float(aspect_ratio),
                "has_text": has_text,
                "confidence": 0.7 if has_text else 0.5
            }
            
            buttons.append(button)
        
        return buttons
    
    def _detect_input_fields(self, image: Image.Image, gray: np.ndarray, edges: np.ndarray) -> List[Dict[str, Any]]:
        """Detect input field elements"""
        
        inputs = []
        
        # Look for rectangular regions (typical for input fields)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < 500 or area > 20000:  # Input fields are usually medium-sized
                continue
            
            x, y, w, h = cv2.boundingRect(contour)
            
            # Input fields are usually wider than tall
            aspect_ratio = w / h if h > 0 else 0
            if aspect_ratio < 2.0 or aspect_ratio > 10.0:
                continue
            
            input_field = {
                "type": "input",
                "bbox": {"x": int(x), "y": int(y), "width": int(w), "height": int(h)},
                "area": int(area),
                "aspect_ratio": float(aspect_ratio),
                "confidence": 0.6
            }
            
            inputs.append(input_field)
        
        return inputs
    
    def _detect_text_regions(self, image: Image.Image, gray: np.ndarray) -> List[Dict[str, Any]]:
        """Detect text regions in image"""
        
        text_regions = []
        
        if not OCR_AVAILABLE:
            return text_regions
        
        try:
            # Use tesseract to find text regions
            data = pytesseract.image_to_data(
                Image.fromarray(gray),
                output_type=pytesseract.Output.DICT,
                config="--psm 6"
            )
            
            for i in range(len(data['text'])):
                text = data['text'][i].strip()
                if text and len(text) > 2:
                    confidence = float(data['conf'][i]) / 100.0
                    if confidence > 0.3:
                        text_region = {
                            "type": "text",
                            "bbox": {
                                "x": data['left'][i],
                                "y": data['top'][i],
                                "width": data['width'][i],
                                "height": data['height'][i]
                            },
                            "text": text,
                            "confidence": confidence
                        }
                        text_regions.append(text_region)
        
        except Exception as e:
            self.logger.warning(f"⚠️ Text region detection failed: {str(e)}")
        
        return text_regions
    
    def _detect_links(self, image: Image.Image, gray: np.ndarray) -> List[Dict[str, Any]]:
        """Detect link elements (simplified)"""
        
        # This is a simplified implementation
        # In practice, links are hard to detect without color information and text analysis
        
        links = []
        
        if OCR_AVAILABLE:
            try:
                # Look for text that might be links (URLs, underlined text, etc.)
                text_data = pytesseract.image_to_data(
                    image,
                    output_type=pytesseract.Output.DICT,
                    config="--psm 6"
                )
                
                import re
                url_pattern = r'http[s]?://|www\.|\.com|\.org'
                
                for i in range(len(text_data['text'])):
                    text = text_data['text'][i].strip()
                    if text and re.search(url_pattern, text, re.IGNORECASE):
                        link = {
                            "type": "link",
                            "bbox": {
                                "x": text_data['left'][i],
                                "y": text_data['top'][i],
                                "width": text_data['width'][i],
                                "height": text_data['height'][i]
                            },
                            "text": text,
                            "confidence": 0.6
                        }
                        links.append(link)
                
            except Exception as e:
                self.logger.warning(f"⚠️ Link detection failed: {str(e)}")
        
        return links
    
    def _region_has_text(self, region: np.ndarray) -> bool:
        """Check if image region likely contains text"""
        
        if region.size == 0:
            return False
        
        # Simple heuristic: check for variation in pixel values
        std_dev = np.std(region)
        return std_dev > 20  # Arbitrary threshold
    
    def _post_process_elements(self, elements: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Post-process detected elements to remove duplicates and merge overlapping"""
        
        if not elements:
            return elements
        
        # Sort by area (larger first)
        elements.sort(key=lambda x: x.get("area", x.get("bbox", {}).get("width", 0) * x.get("bbox", {}).get("height", 0)), reverse=True)
        
        # Remove overlapping elements
        filtered_elements = []
        
        for element in elements:
            bbox1 = element.get("bbox", {})
            is_duplicate = False
            
            for existing in filtered_elements:
                bbox2 = existing.get("bbox", {})
                
                # Calculate overlap
                overlap = self._calculate_overlap(bbox1, bbox2)
                if overlap > 0.7:  # 70% overlap threshold
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                filtered_elements.append(element)
        
        return filtered_elements
    
    def _calculate_overlap(self, bbox1: Dict[str, int], bbox2: Dict[str, int]) -> float:
        """Calculate overlap ratio between two bounding boxes"""
        
        if not bbox1 or not bbox2:
            return 0.0
        
        x1, y1, w1, h1 = bbox1.get("x", 0), bbox1.get("y", 0), bbox1.get("width", 0), bbox1.get("height", 0)
        x2, y2, w2, h2 = bbox2.get("x", 0), bbox2.get("y", 0), bbox2.get("width", 0), bbox2.get("height", 0)
        
        # Calculate intersection
        left = max(x1, x2)
        top = max(y1, y2)
        right = min(x1 + w1, x2 + w2)
        bottom = min(y1 + h1, y2 + h2)
        
        if left < right and top < bottom:
            intersection_area = (right - left) * (bottom - top)
            area1 = w1 * h1
            area2 = w2 * h2
            union_area = area1 + area2 - intersection_area
            
            return intersection_area / union_area if union_area > 0 else 0.0
        
        return 0.0
    
    def _analyze_colors(self, image: Image.Image) -> Dict[str, Any]:
        """Analyze color composition of image"""
        
        # Convert to numpy array
        img_array = np.array(image)
        
        # Calculate color statistics
        if len(img_array.shape) == 3:  # Color image
            r_mean, g_mean, b_mean = np.mean(img_array, axis=(0, 1))
            color_analysis = {
                "is_color": True,
                "dominant_colors": {
                    "red": float(r_mean),
                    "green": float(g_mean),
                    "blue": float(b_mean)
                },
                "brightness": float(np.mean(img_array)),
                "contrast": float(np.std(img_array))
            }
        else:  # Grayscale
            color_analysis = {
                "is_color": False,
                "brightness": float(np.mean(img_array)),
                "contrast": float(np.std(img_array))
            }
        
        return color_analysis
    
    def _detect_layout_regions(self, gray: np.ndarray) -> List[Dict[str, Any]]:
        """Detect major layout regions in image"""
        
        # Simplified layout detection using contours
        edges = cv2.Canny(gray, 30, 100)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        regions = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 1000:  # Only large regions
                x, y, w, h = cv2.boundingRect(contour)
                regions.append({
                    "bbox": {"x": int(x), "y": int(y), "width": int(w), "height": int(h)},
                    "area": int(area)
                })
        
        return regions
    
    def _calculate_text_density(self, image: Image.Image) -> float:
        """Calculate text density in image"""
        
        if not OCR_AVAILABLE:
            return 0.0
        
        try:
            text = pytesseract.image_to_string(image, config="--psm 6")
            word_count = len(text.split())
            image_area = image.width * image.height
            return word_count / (image_area / 10000)  # Words per 10k pixels
        except:
            return 0.0
    
    def _calculate_ui_complexity(self, gray: np.ndarray) -> float:
        """Calculate UI complexity score"""
        
        # Use edge density as a proxy for UI complexity
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.sum(edges > 0) / edges.size
        return min(edge_density * 10, 1.0)  # Normalize to 0-1
    
    def _detect_mobile_indicators(self, image: Image.Image) -> Dict[str, Any]:
        """Detect indicators that suggest mobile interface"""
        
        aspect_ratio = image.width / image.height
        
        indicators = {
            "portrait_aspect": aspect_ratio < 0.8,  # Typical mobile portrait
            "narrow_width": image.width < 500,
            "mobile_aspect_ratio": 0.4 < aspect_ratio < 0.7,
            "score": 0.0
        }
        
        # Calculate mobile score
        score = 0.0
        if indicators["portrait_aspect"]:
            score += 0.4
        if indicators["narrow_width"]:
            score += 0.3
        if indicators["mobile_aspect_ratio"]:
            score += 0.3
        
        indicators["score"] = score
        return indicators
    
    def _detect_web_indicators(self, image: Image.Image) -> Dict[str, Any]:
        """Detect indicators that suggest web interface"""
        
        aspect_ratio = image.width / image.height
        
        indicators = {
            "landscape_aspect": aspect_ratio > 1.2,
            "wide_width": image.width > 800,
            "web_aspect_ratio": aspect_ratio > 1.3,
            "score": 0.0
        }
        
        # Calculate web score
        score = 0.0
        if indicators["landscape_aspect"]:
            score += 0.4
        if indicators["wide_width"]:
            score += 0.3
        if indicators["web_aspect_ratio"]:
            score += 0.3
        
        indicators["score"] = score
        return indicators
    
    def _calculate_platform_scores(self, layout_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate platform detection scores"""
        
        mobile_score = layout_analysis.get("mobile_indicators", {}).get("score", 0.0)
        web_score = layout_analysis.get("web_indicators", {}).get("score", 0.0)
        
        # Determine most likely platform
        if mobile_score > web_score and mobile_score > 0.5:
            likely_platform = "mobile"
        elif web_score > mobile_score and web_score > 0.5:
            likely_platform = "web"
        else:
            likely_platform = "unknown"
        
        return {
            "mobile_score": mobile_score,
            "web_score": web_score,
            "likely_platform": likely_platform,
            "confidence": max(mobile_score, web_score)
        }
    
    def _calculate_contrast_improvement(self, original: np.ndarray, enhanced: np.ndarray) -> float:
        """Calculate contrast improvement ratio"""
        
        original_contrast = np.std(original)
        enhanced_contrast = np.std(enhanced)
        
        if original_contrast > 0:
            return enhanced_contrast / original_contrast
        return 1.0
    
    def _calculate_sharpness_improvement(self, original: np.ndarray, enhanced: np.ndarray) -> float:
        """Calculate sharpness improvement ratio"""
        
        # Use Laplacian variance as sharpness metric
        original_sharpness = cv2.Laplacian(cv2.cvtColor(original, cv2.COLOR_RGB2GRAY) if len(original.shape) == 3 else original, cv2.CV_64F).var()
        enhanced_sharpness = cv2.Laplacian(cv2.cvtColor(enhanced, cv2.COLOR_RGB2GRAY) if len(enhanced.shape) == 3 else enhanced, cv2.CV_64F).var()
        
        if original_sharpness > 0:
            return enhanced_sharpness / original_sharpness
        return 1.0
    
    def _calculate_noise_reduction(self, original: np.ndarray, enhanced: np.ndarray) -> float:
        """Calculate noise reduction ratio"""
        
        # Simplified noise estimation using high-frequency content
        original_noise = np.std(cv2.GaussianBlur(original, (3, 3), 0) - original)
        enhanced_noise = np.std(cv2.GaussianBlur(enhanced, (3, 3), 0) - enhanced)
        
        if original_noise > 0:
            return 1.0 - (enhanced_noise / original_noise)
        return 0.0

# Global image processor instance
_image_processor: Optional[ImageProcessor] = None

def get_image_processor() -> ImageProcessor:
    """Get global image processor instance"""
    
    global _image_processor
    if _image_processor is None:
        _image_processor = ImageProcessor()
    
    return _image_processor

# Convenience functions
def enhance_image(image_input: Union[Image.Image, bytes, str, Path], enhancement_type: str = "general") -> Optional[Image.Image]:
    """Quick image enhancement"""
    processor = get_image_processor()
    result = processor.enhance_image_for_ocr(image_input, enhancement_type)
    return result.get("enhanced_image")

def detect_ui_elements(image_input: Union[Image.Image, bytes, str, Path]) -> List[Dict[str, Any]]:
    """Quick UI element detection"""
    processor = get_image_processor()
    result = processor.detect_ui_elements(image_input)
    return result.get("elements", [])

if __name__ == "__main__":
    # Test image tools
    print("🧪 Testing Image Tools...")
    
    processor = ImageProcessor()
    
    if processor.available:
        print("✅ Image processor available")
        
        # Create test image
        test_image = Image.new('RGB', (800, 600), color='white')
        draw = ImageDraw.Draw(test_image)
        
        # Draw some test elements
        draw.rectangle([50, 50, 200, 100], outline='black', width=2)  # Button
        draw.rectangle([50, 150, 400, 180], outline='black', width=1)  # Input
        draw.text((60, 70), "Test Button", fill='black')
        draw.text((60, 160), "Enter text here...", fill='gray')
        
        # Test enhancement
        enhancement_result = processor.enhance_image_for_ocr(test_image, "ui_elements")
        print(f"✅ Image enhancement: {enhancement_result['success']}")
        
        # Test element detection
        detection_result = processor.detect_ui_elements(test_image)
        print(f"✅ Element detection: {len(detection_result['elements'])} elements found")
        
    else:
        print("⚠️ Image processor not available - install PIL, opencv-python, pytesseract")
    
    print("🎉 Image tools testing completed!")