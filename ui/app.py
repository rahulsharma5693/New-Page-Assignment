"""
Streamlit UI for the AI-Based BDD Test Generator.
Provides a user-friendly interface for generating Gherkin tests.
"""

import streamlit as st
import asyncio
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import validate_config, get_config_summary
from src.browser_automation import BrowserAutomation
from src.hover_detector import HoverDetector
from src.popup_detector import PopupDetector
from src.gherkin_generator import GherkinGenerator

# Fix for asyncio compatibility on Windows
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# Page configuration
st.set_page_config(
    page_title="AI BDD Test Generator",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
    }
    .stTextArea textarea {
        font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
        font-size: 0.85rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #cce5ff;
        border: 1px solid #b8daff;
        color: #004085;
    }
</style>
""", unsafe_allow_html=True)


def run_async(coro):
    """Helper to run async functions in Streamlit."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


async def analyze_and_generate(url: str, include_hover: bool, include_popup: bool):
    """Analyze URL and generate Gherkin tests."""
    browser = BrowserAutomation()
    
    try:
        await browser.start()
        await browser.navigate(url)
        
        # Initialize detectors
        hover_detector = HoverDetector(browser)
        popup_detector = PopupDetector(browser)
        
        # Get detailed information
        hover_info = await hover_detector.get_detailed_hover_info()
        popup_info = await popup_detector.get_comprehensive_popup_info()
        
        # Generate Gherkin scenarios
        generator = GherkinGenerator()
        gherkin_content = await generator.generate_all_scenarios(
            url=url,
            hover_info=hover_info,
            popup_info=popup_info,
            include_hover=include_hover,
            include_popup=include_popup
        )
        
        # Save to file
        output_file = generator.save_to_file(gherkin_content)
        scenarios_count = generator.count_scenarios(gherkin_content)
        
        return {
            'success': True,
            'gherkin_content': gherkin_content,
            'scenarios_count': scenarios_count,
            'output_file': output_file,
            'hover_info': hover_info,
            'popup_info': popup_info
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }
    
    finally:
        await browser.stop()


def main():
    # Header
    st.markdown('<h1 class="main-header">🧪 AI-Based BDD Test Generator</h1>', unsafe_allow_html=True)
    st.markdown("Generate Gherkin-style BDD test scenarios for websites with hover elements and popups.")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Check configuration
        errors = validate_config()
        config = get_config_summary()
        
        if errors:
            st.error("⚠️ Configuration Issues:")
            for error in errors:
                st.warning(error)
        else:
            st.success("✅ Configuration OK")
        
        st.divider()
        
        st.subheader("Settings")
        include_hover = st.checkbox("Include Hover Tests", value=True, help="Generate tests for hover elements like dropdown menus")
        include_popup = st.checkbox("Include Popup Tests", value=True, help="Generate tests for popup/modal elements")
        
        st.divider()
        
        st.subheader("About")
        st.markdown("""
        This tool automatically:
        - 🔍 Analyzes web pages
        - 🖱️ Detects hover elements
        - 💬 Identifies popups/modals
        - 📝 Generates BDD tests
        """)
    
    # Main content
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("📌 Enter URL")
        
        # Example URLs
        st.markdown("**Example URLs:**")
        example_urls = [
            "https://www.tivdak.com/patient-stories/",
            "https://www.nike.com/in/",
            "https://www.apple.com/in/"
        ]
        
        selected_example = st.selectbox(
            "Select an example or enter custom URL:",
            ["Custom URL"] + example_urls
        )
        
        if selected_example == "Custom URL":
            url = st.text_input("URL to analyze:", placeholder="https://example.com")
        else:
            url = selected_example
            st.info(f"Selected: {url}")
        
        generate_btn = st.button("🚀 Generate Tests", type="primary", use_container_width=True)
    
    with col2:
        st.subheader("📋 Generated Gherkin Tests")
        
        if generate_btn and url:
            if errors:
                st.error("Please fix configuration issues before generating tests.")
            else:
                with st.spinner("🔄 Analyzing page and generating tests..."):
                    result = run_async(analyze_and_generate(url, include_hover, include_popup))
                
                if result['success']:
                    st.success(f"✅ Generated {result['scenarios_count']} test scenarios!")
                    st.info(f"📁 Saved to: {result['output_file']}")
                    
                    # Display generated content
                    st.text_area(
                        "Generated Gherkin:",
                        result['gherkin_content'],
                        height=400
                    )
                    
                    # Download button
                    st.download_button(
                        label="📥 Download .feature file",
                        data=result['gherkin_content'],
                        file_name="hover_tests.feature",
                        mime="text/plain"
                    )
                    
                    # Show analysis details in expander
                    with st.expander("📊 Analysis Details"):
                        st.json({
                            'hover_elements_found': len(result['hover_info'].get('menu_structure', [])),
                            'popup_triggers_found': len(result['popup_info'].get('popup_triggers', [])),
                            'external_links': len(result['popup_info'].get('confirmation_triggers', []))
                        })
                else:
                    st.error(f"❌ Error: {result['error']}")
        
        elif generate_btn and not url:
            st.warning("Please enter a URL to analyze.")
        
        else:
            st.info("Enter a URL and click 'Generate Tests' to start.")


if __name__ == "__main__":
    main()
