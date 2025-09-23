"""
PDF Tools - AISA Framework
Specialized PDF processing tools for document analysis and content extraction
"""

import io
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Union, Tuple

# PDF processing imports
try:
    import PyPDF2
    from pdf2image import convert_from_bytes, convert_from_path
    from PIL import Image
    PDF_PROCESSING_AVAILABLE = True
except ImportError:
    PDF_PROCESSING_AVAILABLE = False
    print("⚠️ PDF processing libraries not available")

# OCR imports
try:
    import pytesseract
    import cv2
    import numpy as np
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    print("⚠️ OCR libraries not available")

logger = logging.getLogger(__name__)

class PDFProcessor:
    """
    Advanced PDF processing with text extraction, image conversion, and OCR analysis.
    
    Features:
    - Text extraction from PDF documents
    - PDF to image conversion for OCR processing
    - Page-by-page analysis
    - Metadata extraction
    - Content structure analysis
    - Multi-format output support
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
        if not PDF_PROCESSING_AVAILABLE:
            self.logger.warning("⚠️ PDF processing not available - missing dependencies")
            self.available = False
        else:
            self.available = True
            self.logger.info("✅ PDF processor initialized")
    
    def extract_text_from_pdf(
        self, 
        pdf_input: Union[bytes, str, Path], 
        extract_metadata: bool = True
    ) -> Dict[str, Any]:
        """
        Extract text content from PDF document.
        
        Args:
            pdf_input: PDF as bytes, file path, or Path object
            extract_metadata: Whether to extract PDF metadata
            
        Returns:
            Dictionary with extracted text and metadata
        """
        
        if not self.available:
            return {
                "success": False,
                "error": "PDF processing not available",
                "text": "",
                "pages": []
            }
        
        try:
            # Handle different input types
            if isinstance(pdf_input, (str, Path)):
                with open(pdf_input, 'rb') as file:
                    pdf_data = file.read()
            else:
                pdf_data = pdf_input
            
            # Create PDF reader
            pdf_file = io.BytesIO(pdf_data)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            # Extract text from all pages
            pages_text = []
            full_text = ""
            
            for page_num, page in enumerate(pdf_reader.pages, 1):
                try:
                    page_text = page.extract_text()
                    pages_text.append({
                        "page_number": page_num,
                        "text": page_text,
                        "word_count": len(page_text.split()) if page_text else 0
                    })
                    full_text += page_text + "\n"
                    
                except Exception as e:
                    self.logger.warning(f"⚠️ Failed to extract text from page {page_num}: {str(e)}")
                    pages_text.append({
                        "page_number": page_num,
                        "text": "",
                        "word_count": 0,
                        "error": str(e)
                    })
            
            # Extract metadata
            metadata = {}
            if extract_metadata and pdf_reader.metadata:
                try:
                    metadata = {
                        "title": pdf_reader.metadata.get("/Title", ""),
                        "author": pdf_reader.metadata.get("/Author", ""),
                        "subject": pdf_reader.metadata.get("/Subject", ""),
                        "creator": pdf_reader.metadata.get("/Creator", ""),
                        "producer": pdf_reader.metadata.get("/Producer", ""),
                        "creation_date": str(pdf_reader.metadata.get("/CreationDate", "")),
                        "modification_date": str(pdf_reader.metadata.get("/ModDate", ""))
                    }
                except Exception as e:
                    self.logger.warning(f"⚠️ Failed to extract metadata: {str(e)}")
            
            result = {
                "success": True,
                "text": full_text.strip(),
                "pages": pages_text,
                "page_count": len(pdf_reader.pages),
                "word_count": len(full_text.split()),
                "metadata": metadata,
                "extracted_at": datetime.now().isoformat()
            }
            
            self.logger.info(f"✅ PDF text extracted: {result['page_count']} pages, {result['word_count']} words")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ PDF text extraction failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "text": "",
                "pages": []
            }
    
    def convert_pdf_to_images(
        self,
        pdf_input: Union[bytes, str, Path],
        dpi: int = 300,
        format: str = "PNG",
        first_page: Optional[int] = None,
        last_page: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Convert PDF pages to images for OCR processing.
        
        Args:
            pdf_input: PDF as bytes, file path, or Path object
            dpi: Image resolution (higher = better quality, larger files)
            format: Image format (PNG, JPEG)
            first_page: First page to convert (1-based)
            last_page: Last page to convert (1-based)
            
        Returns:
            Dictionary with converted images
        """
        
        if not self.available:
            return {
                "success": False,
                "error": "PDF processing not available",
                "images": []
            }
        
        try:
            # Convert PDF to images
            if isinstance(pdf_input, (str, Path)):
                images = convert_from_path(
                    pdf_input, 
                    dpi=dpi, 
                    fmt=format.lower(),
                    first_page=first_page,
                    last_page=last_page
                )
            else:
                images = convert_from_bytes(
                    pdf_input, 
                    dpi=dpi, 
                    fmt=format.lower(),
                    first_page=first_page,
                    last_page=last_page
                )
            
            # Process images
            processed_images = []
            for i, image in enumerate(images, 1):
                # Convert PIL image to bytes
                img_bytes = io.BytesIO()
                image.save(img_bytes, format=format)
                img_bytes.seek(0)
                
                processed_images.append({
                    "page_number": (first_page or 1) + i - 1,
                    "image": image,  # PIL Image object
                    "image_bytes": img_bytes.getvalue(),
                    "width": image.width,
                    "height": image.height,
                    "format": format,
                    "size_bytes": len(img_bytes.getvalue())
                })
            
            result = {
                "success": True,
                "images": processed_images,
                "pages_converted": len(processed_images),
                "dpi": dpi,
                "format": format,
                "converted_at": datetime.now().isoformat()
            }
            
            self.logger.info(f"✅ PDF converted to images: {result['pages_converted']} pages at {dpi} DPI")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ PDF to image conversion failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "images": []
            }
    
    def extract_text_with_ocr(
        self,
        pdf_input: Union[bytes, str, Path],
        ocr_config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Extract text using OCR on PDF images (for scanned PDFs or poor text extraction).
        
        Args:
            pdf_input: PDF as bytes, file path, or Path object
            ocr_config: OCR configuration options
            
        Returns:
            Dictionary with OCR-extracted text
        """
        
        if not self.available or not OCR_AVAILABLE:
            return {
                "success": False,
                "error": "PDF processing or OCR not available",
                "text": "",
                "pages": []
            }
        
        try:
            # Convert PDF to images
            images_result = self.convert_pdf_to_images(pdf_input)
            
            if not images_result["success"]:
                return {
                    "success": False,
                    "error": f"Image conversion failed: {images_result.get('error')}",
                    "text": "",
                    "pages": []
                }
            
            # OCR configuration
            ocr_config = ocr_config or {
                "lang": "eng",
                "psm": 6,  # Uniform block of text
                "oem": 3   # Default OCR Engine Mode
            }
            
            # Build tesseract config string
            config_str = f"-l {ocr_config['lang']} --psm {ocr_config['psm']} --oem {ocr_config['oem']}"
            
            # Process each image with OCR
            pages_ocr = []
            full_text = ""
            
            for img_data in images_result["images"]:
                try:
                    # Get PIL image
                    image = img_data["image"]
                    
                    # Preprocess image for better OCR
                    processed_image = self._preprocess_for_ocr(image)
                    
                    # Perform OCR
                    page_text = pytesseract.image_to_string(processed_image, config=config_str)
                    
                    # Get confidence data
                    ocr_data = pytesseract.image_to_data(
                        processed_image,
                        output_type=pytesseract.Output.DICT,
                        config=config_str
                    )
                    
                    # Calculate average confidence
                    confidences = [float(conf) for conf in ocr_data['conf'] if int(conf) > 0]
                    avg_confidence = sum(confidences) / len(confidences) / 100.0 if confidences else 0.0
                    
                    page_result = {
                        "page_number": img_data["page_number"],
                        "text": page_text,
                        "word_count": len(page_text.split()) if page_text else 0,
                        "confidence": avg_confidence,
                        "image_width": img_data["width"],
                        "image_height": img_data["height"]
                    }
                    
                    pages_ocr.append(page_result)
                    full_text += page_text + "\n"
                    
                except Exception as e:
                    self.logger.warning(f"⚠️ OCR failed for page {img_data['page_number']}: {str(e)}")
                    pages_ocr.append({
                        "page_number": img_data["page_number"],
                        "text": "",
                        "word_count": 0,
                        "confidence": 0.0,
                        "error": str(e)
                    })
            
            # Calculate overall statistics
            total_confidence = sum(page.get("confidence", 0) for page in pages_ocr)
            avg_confidence = total_confidence / len(pages_ocr) if pages_ocr else 0.0
            
            result = {
                "success": True,
                "text": full_text.strip(),
                "pages": pages_ocr,
                "page_count": len(pages_ocr),
                "word_count": len(full_text.split()),
                "average_confidence": avg_confidence,
                "ocr_config": ocr_config,
                "extracted_at": datetime.now().isoformat()
            }
            
            self.logger.info(f"✅ PDF OCR completed: {result['page_count']} pages, {avg_confidence:.1%} confidence")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ PDF OCR extraction failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "text": "",
                "pages": []
            }
    
    def analyze_pdf_structure(
        self,
        pdf_input: Union[bytes, str, Path]
    ) -> Dict[str, Any]:
        """
        Analyze PDF document structure and content organization.
        
        Args:
            pdf_input: PDF as bytes, file path, or Path object
            
        Returns:
            Dictionary with structural analysis
        """
        
        if not self.available:
            return {
                "success": False,
                "error": "PDF processing not available"
            }
        
        try:
            # Extract text first
            text_result = self.extract_text_from_pdf(pdf_input)
            
            if not text_result["success"]:
                return {
                    "success": False,
                    "error": f"Text extraction failed: {text_result.get('error')}"
                }
            
            # Analyze structure
            full_text = text_result["text"]
            pages = text_result["pages"]
            
            # Look for common automation patterns
            automation_indicators = self._find_automation_patterns(full_text)
            
            # Analyze content sections
            sections = self._identify_content_sections(full_text)
            
            # Extract potential UI elements mentioned in text
            ui_elements = self._extract_ui_mentions(full_text)
            
            # Calculate readability metrics
            readability = self._calculate_readability(full_text)
            
            structure_analysis = {
                "success": True,
                "document_stats": {
                    "total_pages": len(pages),
                    "total_words": text_result["word_count"],
                    "total_characters": len(full_text),
                    "average_words_per_page": text_result["word_count"] / len(pages) if pages else 0
                },
                "automation_indicators": automation_indicators,
                "content_sections": sections,
                "ui_elements_mentioned": ui_elements,
                "readability_metrics": readability,
                "analysis_confidence": self._calculate_analysis_confidence(automation_indicators, ui_elements),
                "analyzed_at": datetime.now().isoformat()
            }
            
            self.logger.info(f"✅ PDF structure analyzed: {len(automation_indicators)} automation indicators found")
            return structure_analysis
            
        except Exception as e:
            self.logger.error(f"❌ PDF structure analysis failed: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    # Private helper methods
    
    def _preprocess_for_ocr(self, image: Image.Image) -> Image.Image:
        """Preprocess image for better OCR accuracy"""
        
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # Convert to numpy array for OpenCV processing
        img_array = np.array(image)
        
        # Apply noise reduction
        denoised = cv2.bilateralFilter(img_array, 9, 75, 75)
        
        # Enhance contrast
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(denoised)
        
        # Convert back to PIL Image
        return Image.fromarray(enhanced)
    
    def _find_automation_patterns(self, text: str) -> List[Dict[str, Any]]:
        """Find patterns that indicate automation instructions"""
        
        patterns = [
            {"pattern": r"(?i)step\s+\d+", "type": "numbered_steps", "description": "Numbered steps"},
            {"pattern": r"(?i)click\s+(?:on\s+)?(.+)", "type": "click_action", "description": "Click instructions"},
            {"pattern": r"(?i)enter\s+(.+?)\s+(?:in|into|on)", "type": "input_action", "description": "Input instructions"},
            {"pattern": r"(?i)navigate\s+to\s+(.+)", "type": "navigation", "description": "Navigation instructions"},
            {"pattern": r"(?i)select\s+(.+)", "type": "selection", "description": "Selection instructions"},
            {"pattern": r"(?i)tap\s+(?:on\s+)?(.+)", "type": "tap_action", "description": "Mobile tap instructions"},
            {"pattern": r"(?i)swipe\s+(.+)", "type": "swipe_action", "description": "Mobile swipe instructions"},
            {"pattern": r"(?i)verify\s+(.+)", "type": "verification", "description": "Verification steps"}
        ]
        
        found_patterns = []
        
        import re
        for pattern_info in patterns:
            matches = re.findall(pattern_info["pattern"], text)
            if matches:
                found_patterns.append({
                    "type": pattern_info["type"],
                    "description": pattern_info["description"],
                    "count": len(matches),
                    "examples": matches[:3]  # First 3 examples
                })
        
        return found_patterns
    
    def _identify_content_sections(self, text: str) -> List[Dict[str, Any]]:
        """Identify main content sections in the document"""
        
        sections = []
        lines = text.split('\n')
        current_section = None
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # Look for section headers (lines that are short and possibly uppercase)
            if len(line) < 100 and (line.isupper() or line.istitle()):
                if current_section:
                    sections.append(current_section)
                
                current_section = {
                    "title": line,
                    "start_line": i,
                    "content_lines": []
                }
            elif current_section:
                current_section["content_lines"].append(line)
        
        # Add the last section
        if current_section:
            sections.append(current_section)
        
        # Calculate section statistics
        for section in sections:
            section.update({
                "line_count": len(section["content_lines"]),
                "word_count": sum(len(line.split()) for line in section["content_lines"]),
                "content_preview": " ".join(section["content_lines"][:2])[:200] + "..." if section["content_lines"] else ""
            })
        
        return sections
    
    def _extract_ui_mentions(self, text: str) -> List[Dict[str, Any]]:
        """Extract mentions of UI elements in the text"""
        
        ui_keywords = [
            {"keywords": ["button", "btn"], "type": "button"},
            {"keywords": ["field", "input", "textbox", "text box"], "type": "input"},
            {"keywords": ["dropdown", "drop-down", "select", "menu"], "type": "dropdown"},
            {"keywords": ["checkbox", "check box"], "type": "checkbox"},
            {"keywords": ["radio button"], "type": "radio"},
            {"keywords": ["link", "hyperlink"], "type": "link"},
            {"keywords": ["tab"], "type": "tab"},
            {"keywords": ["dialog", "popup", "modal"], "type": "dialog"},
            {"keywords": ["screen", "page", "view"], "type": "screen"}
        ]
        
        ui_elements = []
        
        import re
        for ui_type in ui_keywords:
            for keyword in ui_type["keywords"]:
                pattern = rf"(?i)\b{re.escape(keyword)}\b"
                matches = re.findall(pattern, text)
                if matches:
                    ui_elements.append({
                        "type": ui_type["type"],
                        "keyword": keyword,
                        "count": len(matches)
                    })
        
        # Group by type and sum counts
        grouped_elements = {}
        for element in ui_elements:
            if element["type"] not in grouped_elements:
                grouped_elements[element["type"]] = {"type": element["type"], "count": 0, "keywords": []}
            grouped_elements[element["type"]]["count"] += element["count"]
            grouped_elements[element["type"]]["keywords"].append(element["keyword"])
        
        return list(grouped_elements.values())
    
    def _calculate_readability(self, text: str) -> Dict[str, float]:
        """Calculate basic readability metrics"""
        
        words = text.split()
        sentences = text.split('.')
        
        if not words or not sentences:
            return {"words_per_sentence": 0.0, "characters_per_word": 0.0}
        
        return {
            "words_per_sentence": len(words) / len(sentences),
            "characters_per_word": len(text) / len(words),
            "total_words": len(words),
            "total_sentences": len(sentences)
        }
    
    def _calculate_analysis_confidence(
        self, 
        automation_indicators: List[Dict[str, Any]], 
        ui_elements: List[Dict[str, Any]]
    ) -> float:
        """Calculate confidence in automation content analysis"""
        
        confidence = 0.0
        
        # Base confidence from automation indicators
        if automation_indicators:
            indicator_score = min(len(automation_indicators) * 0.15, 0.6)
            confidence += indicator_score
        
        # Additional confidence from UI elements
        if ui_elements:
            ui_score = min(len(ui_elements) * 0.1, 0.3)
            confidence += ui_score
        
        # Bonus for step-based content
        step_patterns = [ind for ind in automation_indicators if ind["type"] == "numbered_steps"]
        if step_patterns:
            confidence += 0.1
        
        return min(confidence, 1.0)

# Global PDF processor instance
_pdf_processor: Optional[PDFProcessor] = None

def get_pdf_processor() -> PDFProcessor:
    """Get global PDF processor instance"""
    
    global _pdf_processor
    if _pdf_processor is None:
        _pdf_processor = PDFProcessor()
    
    return _pdf_processor

# Convenience functions
def extract_pdf_text(pdf_input: Union[bytes, str, Path]) -> str:
    """Quick text extraction from PDF"""
    processor = get_pdf_processor()
    result = processor.extract_text_from_pdf(pdf_input)
    return result.get("text", "")

def convert_pdf_to_images(pdf_input: Union[bytes, str, Path], dpi: int = 200) -> List[Image.Image]:
    """Quick PDF to images conversion"""
    processor = get_pdf_processor()
    result = processor.convert_pdf_to_images(pdf_input, dpi=dpi)
    return [img["image"] for img in result.get("images", [])]

if __name__ == "__main__":
    # Test PDF tools
    print("🧪 Testing PDF Tools...")
    
    processor = PDFProcessor()
    
    if processor.available:
        print("✅ PDF processor available")
        
        # Test with sample PDF content
        sample_text = """
        Step 1: Open the mobile application
        Step 2: Click on the Login button
        Step 3: Enter username in the username field
        Step 4: Enter password in the password field
        Step 5: Tap the Submit button
        Step 6: Verify successful login
        """
        
        # Analyze structure (simulate)
        print("📊 Testing structure analysis...")
        # This would normally analyze a real PDF
        
    else:
        print("⚠️ PDF processor not available - install PyPDF2, pdf2image, pillow")
    
    print("🎉 PDF tools testing completed!")