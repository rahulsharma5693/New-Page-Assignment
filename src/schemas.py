"""
Pydantic models for request/response schemas.
"""

from pydantic import BaseModel, HttpUrl, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class ElementType(str, Enum):
    """Types of interactive elements detected."""
    HOVER_MENU = "hover_menu"
    HOVER_DROPDOWN = "hover_dropdown"
    HOVER_TOOLTIP = "hover_tooltip"
    HOVER_IMAGE_OVERLAY = "hover_image_overlay"
    POPUP_MODAL = "popup_modal"
    POPUP_DIALOG = "popup_dialog"
    BUTTON = "button"
    LINK = "link"


class DetectedElement(BaseModel):
    """Represents a detected interactive element on the page."""
    element_type: ElementType
    selector: str
    text: Optional[str] = None
    tag_name: str
    attributes: Dict[str, str] = Field(default_factory=dict)
    parent_text: Optional[str] = None
    children_text: List[str] = Field(default_factory=list)
    interactions: List[str] = Field(default_factory=list)
    revealed_content: Optional[str] = None


class HoverElement(BaseModel):
    """Represents a hoverable element with its trigger and revealed content."""
    trigger_selector: str
    trigger_text: Optional[str] = None
    revealed_elements: List[Dict[str, Any]] = Field(default_factory=list)
    dropdown_links: List[Dict[str, str]] = Field(default_factory=list)


class PopupElement(BaseModel):
    """Represents a popup/modal trigger and its content."""
    trigger_selector: str
    trigger_text: Optional[str] = None
    popup_title: Optional[str] = None
    popup_content: Optional[str] = None
    action_buttons: List[str] = Field(default_factory=list)
    destination_url: Optional[str] = None


class AnalyzeRequest(BaseModel):
    """Request model for analyzing a URL."""
    url: str = Field(..., description="The URL to analyze for hover and popup elements")


class AnalyzeResponse(BaseModel):
    """Response model for URL analysis."""
    url: str
    page_title: Optional[str] = None
    hover_elements: List[HoverElement] = Field(default_factory=list)
    popup_elements: List[PopupElement] = Field(default_factory=list)
    total_elements_analyzed: int = 0
    analysis_time_seconds: float = 0.0


class GenerateRequest(BaseModel):
    """Request model for generating Gherkin tests."""
    url: str = Field(..., description="The URL to generate tests for")
    include_hover_tests: bool = Field(default=True, description="Include hover element tests")
    include_popup_tests: bool = Field(default=True, description="Include popup/modal tests")
    output_file: Optional[str] = Field(default=None, description="Optional output filename")


class GherkinScenario(BaseModel):
    """Represents a single Gherkin scenario."""
    feature_name: str
    scenario_name: str
    steps: List[str]


class GenerateResponse(BaseModel):
    """Response model for Gherkin generation."""
    url: str
    gherkin_content: str
    scenarios_count: int
    output_file: Optional[str] = None
    generation_time_seconds: float = 0.0


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = "healthy"
    version: str
    config: Dict[str, Any]
