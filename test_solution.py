"""
Test script to verify the AI BDD Test Generator works correctly.
Run this script to test the solution with a sample URL.
"""

import asyncio
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.config import validate_config, get_config_summary
from src.browser_automation import BrowserAutomation
from src.dom_analyzer import DOMAnalyzer
from src.hover_detector import HoverDetector
from src.popup_detector import PopupDetector


async def test_browser_automation():
    """Test basic browser automation."""
    print("\n=== Testing Browser Automation ===")
    
    browser = BrowserAutomation()
    try:
        await browser.start()
        print("✅ Browser started successfully")
        
        # Navigate to a test URL
        url = "https://www.tivdak.com/patient-stories/"
        print(f"Navigating to: {url}")
        
        page_info = await browser.navigate(url)
        print(f"✅ Navigation successful")
        print(f"   Page title: {page_info.get('title', 'N/A')}")
        
        # Get hoverable elements
        hover_elements = await browser.find_hoverable_elements()
        print(f"✅ Found {len(hover_elements)} potential hover elements")
        
        # Get popup triggers
        popup_triggers = await browser.find_popup_triggers()
        print(f"✅ Found {len(popup_triggers)} potential popup triggers")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False
    
    finally:
        await browser.stop()
        print("✅ Browser closed")


async def test_hover_detector():
    """Test hover detection functionality."""
    print("\n=== Testing Hover Detector ===")
    
    browser = BrowserAutomation()
    try:
        await browser.start()
        await browser.navigate("https://www.tivdak.com/patient-stories/")
        
        hover_detector = HoverDetector(browser)
        hover_info = await hover_detector.get_detailed_hover_info()
        
        print(f"✅ Menu structure items: {len(hover_info.get('menu_structure', []))}")
        print(f"✅ CSS hover elements: {len(hover_info.get('css_hover_elements', []))}")
        print(f"✅ Detected hover elements: {len(hover_info.get('detected_hover_elements', []))}")
        
        # Print some sample menu items
        menu_items = hover_info.get('menu_structure', [])[:5]
        if menu_items:
            print("\n   Sample menu items:")
            for item in menu_items:
                submenu = item.get('submenuItems', [])
                if submenu:
                    print(f"   - {item.get('text')} (has {len(submenu)} submenu items)")
                else:
                    print(f"   - {item.get('text')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False
    
    finally:
        await browser.stop()


async def test_popup_detector():
    """Test popup detection functionality."""
    print("\n=== Testing Popup Detector ===")
    
    browser = BrowserAutomation()
    try:
        await browser.start()
        await browser.navigate("https://www.tivdak.com/patient-stories/")
        
        popup_detector = PopupDetector(browser)
        popup_info = await popup_detector.get_comprehensive_popup_info()
        
        print(f"✅ Popup triggers found: {popup_info.get('total_triggers', 0)}")
        print(f"✅ External links found: {popup_info.get('external_links_count', 0)}")
        
        # Print some sample triggers
        triggers = popup_info.get('popup_triggers', [])[:5]
        if triggers:
            print("\n   Sample popup triggers:")
            for t in triggers:
                print(f"   - {t.get('tag')}: '{t.get('text', '')[:40]}...'")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False
    
    finally:
        await browser.stop()


def test_config():
    """Test configuration."""
    print("\n=== Testing Configuration ===")
    
    errors = validate_config()
    config = get_config_summary()
    
    print(f"   Groq API Key Set: {config.get('groq_api_key_set')}")
    print(f"   Model: {config.get('groq_model')}")
    print(f"   Headless: {config.get('headless')}")
    print(f"   Output Dir: {config.get('output_dir')}")
    
    if errors:
        print("\n⚠️ Configuration Warnings:")
        for error in errors:
            print(f"   - {error}")
        return False
    else:
        print("\n✅ Configuration OK")
        return True


async def main():
    print("=" * 60)
    print("AI BDD Test Generator - Verification Tests")
    print("=" * 60)
    
    # Test configuration
    config_ok = test_config()
    
    # Test browser automation
    browser_ok = await test_browser_automation()
    
    # Test hover detector
    hover_ok = await test_hover_detector()
    
    # Test popup detector
    popup_ok = await test_popup_detector()
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Configuration:      {'✅ PASS' if config_ok else '⚠️ WARNING (API key not set)'}")
    print(f"Browser Automation: {'✅ PASS' if browser_ok else '❌ FAIL'}")
    print(f"Hover Detection:    {'✅ PASS' if hover_ok else '❌ FAIL'}")
    print(f"Popup Detection:    {'✅ PASS' if popup_ok else '❌ FAIL'}")
    print()
    
    if browser_ok and hover_ok and popup_ok:
        print("🎉 All tests passed! The solution is ready.")
        if not config_ok:
            print("⚠️  Add your GROQ_API_KEY to .env to enable Gherkin generation.")
    else:
        print("❌ Some tests failed. Please check the errors above.")


if __name__ == "__main__":
    asyncio.run(main())
