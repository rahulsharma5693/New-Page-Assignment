"""
Main FastAPI application for the AI-Based BDD Test Generator.
Provides REST API endpoints for analyzing URLs and generating Gherkin tests.
"""

import time
import asyncio
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse
from typing import Optional

from src import __version__
from src.config import validate_config, get_config_summary, OUTPUT_DIR
from src.schemas import (
    AnalyzeRequest, AnalyzeResponse,
    GenerateRequest, GenerateResponse,
    HealthResponse, HoverElement, PopupElement
)
from src.browser_automation import BrowserAutomation
from src.dom_analyzer import DOMAnalyzer
from src.hover_detector import HoverDetector
from src.popup_detector import PopupDetector
from src.gherkin_generator import GherkinGenerator


# Initialize FastAPI app
app = FastAPI(
    title="AI-Based BDD Test Generator",
    description="Dynamically generates Gherkin-style BDD test scenarios for websites with hover elements and popups",
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_class=PlainTextResponse)
async def root():
    """Root endpoint with basic info."""
    return f"""
AI-Based BDD Test Generator v{__version__}
==========================================

API Endpoints:
- GET  /health          - Health check
- POST /analyze         - Analyze a URL for hover/popup elements
- POST /generate        - Generate Gherkin tests for a URL
- GET  /docs            - Interactive API documentation

Usage:
1. POST to /analyze with {{"url": "https://example.com"}} to analyze a page
2. POST to /generate with {{"url": "https://example.com"}} to generate tests
"""


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    errors = validate_config()
    
    return HealthResponse(
        status="healthy" if not errors else "degraded",
        version=__version__,
        config=get_config_summary()
    )


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_url(request: AnalyzeRequest):
    """
    Analyze a URL for hover and popup elements.
    
    This endpoint:
    1. Navigates to the URL using Playwright
    2. Analyzes the DOM for interactive elements
    3. Detects hover-triggered behaviors
    4. Identifies popup/modal triggers
    """
    start_time = time.time()
    
    browser = BrowserAutomation()
    
    try:
        # Start browser and navigate
        await browser.start()
        page_info = await browser.navigate(request.url)
        
        # Get page HTML for DOM analysis
        html_content = await browser.get_page_html()
        dom_analyzer = DOMAnalyzer(html_content)
        
        # Initialize detectors
        hover_detector = HoverDetector(browser)
        popup_detector = PopupDetector(browser)
        
        # Detect hover elements
        hover_info = await hover_detector.get_detailed_hover_info()
        hover_elements = [
            HoverElement(**el) for el in hover_info.get('detected_hover_elements', [])
        ]
        
        # Detect popup triggers
        popup_info = await popup_detector.get_comprehensive_popup_info()
        popup_elements = [
            PopupElement(
                trigger_selector=t.get('selector', ''),
                trigger_text=t.get('text', ''),
                popup_title=None,
                popup_content=None,
                action_buttons=[],
                destination_url=t.get('href')
            )
            for t in popup_info.get('popup_triggers', [])[:10]
        ]
        
        analysis_time = time.time() - start_time
        
        return AnalyzeResponse(
            url=request.url,
            page_title=page_info.get('title'),
            hover_elements=hover_elements,
            popup_elements=popup_elements,
            total_elements_analyzed=len(hover_elements) + len(popup_elements),
            analysis_time_seconds=round(analysis_time, 2)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
    
    finally:
        await browser.stop()


@app.post("/generate", response_model=GenerateResponse)
async def generate_tests(request: GenerateRequest):
    """
    Generate Gherkin BDD test scenarios for a URL.
    
    This endpoint:
    1. Analyzes the URL for interactive elements
    2. Uses Groq LLM to generate Gherkin scenarios
    3. Saves the output to a .feature file
    """
    start_time = time.time()
    
    # Validate configuration
    errors = validate_config()
    if errors:
        raise HTTPException(
            status_code=503,
            detail=f"Configuration error: {'; '.join(errors)}"
        )
    
    browser = BrowserAutomation()
    
    try:
        # Start browser and navigate
        await browser.start()
        await browser.navigate(request.url)
        
        # Initialize detectors
        hover_detector = HoverDetector(browser)
        popup_detector = PopupDetector(browser)
        
        # Get detailed information
        hover_info = await hover_detector.get_detailed_hover_info()
        popup_info = await popup_detector.get_comprehensive_popup_info()
        
        # Generate Gherkin scenarios
        generator = GherkinGenerator()
        gherkin_content = await generator.generate_all_scenarios(
            url=request.url,
            hover_info=hover_info,
            popup_info=popup_info,
            include_hover=request.include_hover_tests,
            include_popup=request.include_popup_tests
        )
        
        # Save to file
        output_file = generator.save_to_file(gherkin_content, request.output_file)
        scenarios_count = generator.count_scenarios(gherkin_content)
        
        generation_time = time.time() - start_time
        
        return GenerateResponse(
            url=request.url,
            gherkin_content=gherkin_content,
            scenarios_count=scenarios_count,
            output_file=output_file,
            generation_time_seconds=round(generation_time, 2)
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")
    
    finally:
        await browser.stop()


@app.get("/output/{filename}")
async def get_output_file(filename: str):
    """Download a generated .feature file."""
    filepath = OUTPUT_DIR / filename
    
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=filepath,
        filename=filename,
        media_type="text/plain"
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
