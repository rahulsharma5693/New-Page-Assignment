"""
Hover element detector module.
Dynamically detects hover-triggered behaviors on web pages.
"""

from typing import List, Dict, Any, Optional
from src.browser_automation import BrowserAutomation
from src.schemas import HoverElement


class HoverDetector:
    """
    Detects and analyzes hover-triggered elements on web pages.
    Works with the browser automation module to simulate hover interactions.
    """
    
    def __init__(self, browser: BrowserAutomation):
        self.browser = browser
    
    async def detect_hover_elements(self) -> List[HoverElement]:
        """
        Detect all hoverable elements on the current page.
        Returns a list of HoverElement objects with their details.
        """
        detected_elements = []
        
        # Get potential hoverable elements from the browser
        hoverable_candidates = await self.browser.find_hoverable_elements()
        
        # Filter for navigation-related elements (most likely to have hover behavior)
        nav_elements = [el for el in hoverable_candidates if el.get('parentNav') or el.get('type') == 'nav_link']
        
        # Analyze each candidate
        analyzed_selectors = set()
        
        for element in nav_elements[:20]:  # Limit to prevent too many interactions
            selector = element.get('selector', '')
            
            if not selector or selector in analyzed_selectors:
                continue
            
            analyzed_selectors.add(selector)
            
            # Simulate hover and capture results
            hover_result = await self.browser.simulate_hover(selector)
            
            if hover_result.get('success') and (hover_result.get('dropdown_links') or hover_result.get('revealed_elements', 0) > 0):
                hover_element = HoverElement(
                    trigger_selector=selector,
                    trigger_text=element.get('text', ''),
                    revealed_elements=[],
                    dropdown_links=hover_result.get('dropdown_links', [])
                )
                detected_elements.append(hover_element)
        
        return detected_elements
    
    async def analyze_menu_structure(self) -> List[Dict[str, Any]]:
        """
        Analyze the navigation menu structure.
        Returns detailed information about menu items and their dropdowns.
        """
        menu_structure = await self.browser.page.evaluate('''
            () => {
                const menus = [];
                
                // Find main nav elements
                document.querySelectorAll('nav, header, [role="navigation"]').forEach(nav => {
                    const menuItems = nav.querySelectorAll('a, button');
                    
                    menuItems.forEach(item => {
                        const text = item.textContent?.trim();
                        if (text && text.length > 0 && text.length < 50) {
                            // Check for submenu/dropdown
                            const parent = item.closest('li') || item.parentElement;
                            const submenu = parent?.querySelector('ul, [class*="dropdown"], [class*="submenu"]');
                            
                            const menuItem = {
                                text: text,
                                href: item.href || null,
                                hasSubmenu: !!submenu,
                                submenuItems: []
                            };
                            
                            if (submenu) {
                                submenu.querySelectorAll('a').forEach(subItem => {
                                    const subText = subItem.textContent?.trim();
                                    if (subText && subText.length > 0) {
                                        menuItem.submenuItems.push({
                                            text: subText,
                                            href: subItem.href || null
                                        });
                                    }
                                });
                            }
                            
                            if (menuItem.submenuItems.length > 0 || text.length > 2) {
                                menus.push(menuItem);
                            }
                        }
                    });
                });
                
                // Remove duplicates
                const seen = new Set();
                return menus.filter(item => {
                    const key = item.text + JSON.stringify(item.submenuItems);
                    if (seen.has(key)) return false;
                    seen.add(key);
                    return true;
                });
            }
        ''')
        
        return menu_structure
    
    async def detect_css_hover_rules(self) -> List[Dict[str, Any]]:
        """
        Detect elements that have CSS :hover rules defined.
        """
        hover_rules = await self.browser.page.evaluate('''
            () => {
                const elementsWithHover = [];
                
                // Get all stylesheets
                try {
                    for (const sheet of document.styleSheets) {
                        try {
                            const rules = sheet.cssRules || sheet.rules;
                            if (!rules) continue;
                            
                            for (const rule of rules) {
                                if (rule.selectorText && rule.selectorText.includes(':hover')) {
                                    // Extract base selector (before :hover)
                                    const baseSelector = rule.selectorText.split(':hover')[0].trim();
                                    if (baseSelector) {
                                        const elements = document.querySelectorAll(baseSelector);
                                        elements.forEach(el => {
                                            if (el.offsetParent !== null) { // Visible only
                                                const text = el.textContent?.trim().substring(0, 50);
                                                if (text) {
                                                    elementsWithHover.push({
                                                        selector: baseSelector,
                                                        text: text,
                                                        tag: el.tagName.toLowerCase()
                                                    });
                                                }
                                            }
                                        });
                                    }
                                }
                            }
                        } catch (e) {
                            // Cross-origin stylesheets will throw
                            continue;
                        }
                    }
                } catch (e) {
                    // Ignore errors
                }
                
                // Remove duplicates
                const seen = new Set();
                return elementsWithHover.filter(item => {
                    if (seen.has(item.selector)) return false;
                    seen.add(item.selector);
                    return true;
                }).slice(0, 30);
            }
        ''')
        
        return hover_rules
    
    async def get_detailed_hover_info(self) -> Dict[str, Any]:
        """
        Get comprehensive hover element information.
        Combines multiple detection strategies.
        """
        # Get menu structure
        menu_structure = await self.analyze_menu_structure()
        
        # Get CSS hover rules
        css_hover_elements = await self.detect_css_hover_rules()
        
        # Detect actual hover behaviors
        detected_elements = await self.detect_hover_elements()
        
        return {
            'menu_structure': menu_structure,
            'css_hover_elements': css_hover_elements,
            'detected_hover_elements': [el.model_dump() for el in detected_elements],
            'total_hover_candidates': len(menu_structure) + len(css_hover_elements)
        }
