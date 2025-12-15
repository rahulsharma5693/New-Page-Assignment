"""
Popup/Modal detector module.
Detects popup triggers and analyzes popup behavior on web pages.
"""

from typing import List, Dict, Any
from src.browser_automation import BrowserAutomation
from src.schemas import PopupElement


class PopupDetector:
    """
    Detects and analyzes popup/modal elements on web pages.
    Works with the browser automation module to trigger and analyze popups.
    """
    
    def __init__(self, browser: BrowserAutomation):
        self.browser = browser
    
    async def find_popup_triggers(self) -> List[Dict[str, Any]]:
        """
        Find elements that are likely to trigger popups.
        """
        return await self.browser.find_popup_triggers()
    
    async def detect_popups(self, max_triggers: int = 10) -> List[PopupElement]:
        """
        Detect popups by actually clicking potential trigger elements.
        Returns a list of PopupElement objects for triggers that produced popups.
        """
        detected_popups = []
        
        # Get potential popup triggers
        triggers = await self.find_popup_triggers()
        
        # Filter for most likely popup triggers
        high_priority_triggers = [
            t for t in triggers 
            if t.get('text') and (
                'learn more' in t.get('text', '').lower() or
                'view' in t.get('text', '').lower() or
                'open' in t.get('text', '').lower() or
                t.get('hasOnClick') or
                'modal' in str(t.get('dataAttributes', {})).lower()
            )
        ]
        
        analyzed_texts = set()
        
        for trigger in high_priority_triggers[:max_triggers]:
            trigger_text = trigger.get('text', '')
            
            # Skip if we've already analyzed a similar button
            if trigger_text.lower() in analyzed_texts:
                continue
            
            analyzed_texts.add(trigger_text.lower())
            
            try:
                # Store current URL to navigate back if needed
                current_url = self.browser.page.url
                
                # Try clicking the trigger
                result = await self.browser.simulate_click_and_detect_popup(trigger.get('selector', ''))
                
                if result.get('popup_detected'):
                    popup = PopupElement(
                        trigger_selector=trigger.get('selector', ''),
                        trigger_text=trigger_text,
                        popup_title=result.get('popup_title'),
                        popup_content=result.get('popup_content'),
                        action_buttons=result.get('action_buttons', []),
                        destination_url=result.get('new_url')
                    )
                    detected_popups.append(popup)
                
                # Navigate back if URL changed
                if result.get('url_changed'):
                    await self.browser.navigate(current_url)
                    
            except Exception as e:
                # Continue with other triggers if one fails
                continue
        
        return detected_popups
    
    async def analyze_popup_patterns(self) -> Dict[str, Any]:
        """
        Analyze common popup patterns on the page.
        """
        patterns = await self.browser.page.evaluate('''
            () => {
                const patterns = {
                    modal_elements: [],
                    overlay_elements: [],
                    dialog_elements: [],
                    external_links: []
                };
                
                // Find modal containers
                document.querySelectorAll('[class*="modal"], [role="dialog"]').forEach(el => {
                    patterns.modal_elements.push({
                        classes: el.className,
                        id: el.id,
                        visible: el.offsetParent !== null
                    });
                });
                
                // Find overlay elements
                document.querySelectorAll('[class*="overlay"], [class*="backdrop"]').forEach(el => {
                    patterns.overlay_elements.push({
                        classes: el.className,
                        visible: el.offsetParent !== null
                    });
                });
                
                // Find dialog elements
                document.querySelectorAll('dialog').forEach(el => {
                    patterns.dialog_elements.push({
                        open: el.open,
                        id: el.id
                    });
                });
                
                // Find external links that might show confirmation popups
                document.querySelectorAll('a[target="_blank"], a[rel*="external"]').forEach(el => {
                    const text = el.textContent?.trim();
                    if (text && el.href) {
                        patterns.external_links.push({
                            text: text.substring(0, 50),
                            href: el.href
                        });
                    }
                });
                
                return patterns;
            }
        ''')
        
        return patterns
    
    async def detect_confirmation_popups(self) -> List[Dict[str, Any]]:
        """
        Specifically detect confirmation-style popups (like "You are now leaving...").
        """
        confirmation_triggers = []
        
        # Find links that might trigger confirmation popups
        external_links = await self.browser.page.evaluate('''
            () => {
                const links = [];
                document.querySelectorAll('a').forEach(el => {
                    const href = el.href || '';
                    const currentHost = window.location.hostname;
                    
                    // Check if link goes to external domain
                    try {
                        const linkUrl = new URL(href);
                        if (linkUrl.hostname !== currentHost && linkUrl.hostname !== '') {
                            links.push({
                                text: el.textContent?.trim().substring(0, 50) || '',
                                href: href,
                                selector: getSelector(el)
                            });
                        }
                    } catch (e) {
                        // Invalid URL, skip
                    }
                });
                
                function getSelector(el) {
                    if (el.id) return '#' + el.id;
                    let path = [];
                    while (el && el.nodeType === Node.ELEMENT_NODE) {
                        let selector = el.tagName.toLowerCase();
                        if (el.id) {
                            path.unshift('#' + el.id);
                            break;
                        }
                        path.unshift(selector);
                        el = el.parentElement;
                        if (path.length > 3) break;
                    }
                    return path.join(' > ');
                }
                
                return links.slice(0, 20);
            }
        ''')
        
        return external_links
    
    async def get_comprehensive_popup_info(self) -> Dict[str, Any]:
        """
        Get comprehensive information about popup elements on the page.
        """
        # Get all popup triggers
        triggers = await self.find_popup_triggers()
        
        # Analyze popup patterns
        patterns = await self.analyze_popup_patterns()
        
        # Find confirmation popup triggers
        confirmation_triggers = await self.detect_confirmation_popups()
        
        return {
            'popup_triggers': triggers,
            'popup_patterns': patterns,
            'confirmation_triggers': confirmation_triggers,
            'total_triggers': len(triggers),
            'external_links_count': len(confirmation_triggers)
        }
