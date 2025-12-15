"""
Browser automation module using Playwright.
Handles navigation, DOM capture, and interaction simulation.
"""

import asyncio
from typing import Optional, Dict, Any, List, Tuple
from playwright.async_api import async_playwright, Browser, Page, BrowserContext
from src.config import HEADLESS, BROWSER_TIMEOUT


class BrowserAutomation:
    """
    Playwright-based browser controller for web page analysis.
    Handles navigation, DOM snapshots, and element interactions.
    """
    
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self._playwright = None
    
    async def start(self):
        """Initialize the browser."""
        self._playwright = await async_playwright().start()
        self.browser = await self._playwright.chromium.launch(
            headless=HEADLESS,
            args=['--disable-web-security', '--disable-features=IsolateOrigins,site-per-process']
        )
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        self.page = await self.context.new_page()
        self.page.set_default_timeout(BROWSER_TIMEOUT)
    
    async def stop(self):
        """Close the browser and cleanup."""
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self._playwright:
            await self._playwright.stop()
    
    async def navigate(self, url: str) -> Dict[str, Any]:
        """
        Navigate to a URL and wait for page load.
        Returns page metadata.
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        try:
            response = await self.page.goto(url, wait_until='domcontentloaded', timeout=BROWSER_TIMEOUT)
            await self.page.wait_for_load_state('networkidle', timeout=10000)
        except Exception as e:
            print(f"Warning: Navigation timeout or error: {str(e)}")
            # Continue anyway as the page might be loaded enough to work with
            if not self.page.url or self.page.url == "about:blank":
                raise e
            response = None
        
        title = await self.page.title()
        
        return {
            'url': url,
            'title': title,
            'status': response.status if response else None
        }
    
    async def get_page_html(self) -> str:
        """Get the full HTML content of the page."""
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")
        return await self.page.content()
    
    async def get_element_html(self, selector: str) -> Optional[str]:
        """Get the outer HTML of a specific element."""
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        try:
            element = await self.page.query_selector(selector)
            if element:
                return await element.evaluate('el => el.outerHTML')
        except Exception:
            pass
        return None
    
    async def find_hoverable_elements(self) -> List[Dict[str, Any]]:
        """
        Find all potentially hoverable elements on the page.
        Uses multiple strategies to detect hover-interactive elements.
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        # JavaScript to find hoverable elements
        hover_elements = await self.page.evaluate('''
            () => {
                const hoverableElements = [];
                const seen = new Set();
                
                // Strategy 1: Find nav elements with dropdowns
                document.querySelectorAll('nav a, nav button, .nav a, .navbar a, [class*="nav"] a, header a').forEach(el => {
                    const key = el.outerHTML.substring(0, 100);
                    if (!seen.has(key)) {
                        seen.add(key);
                        hoverableElements.push({
                            selector: getUniqueSelector(el),
                            tag: el.tagName.toLowerCase(),
                            text: el.textContent?.trim().substring(0, 100) || '',
                            hasDropdown: el.closest('[class*="dropdown"]') !== null || 
                                        el.querySelector('[class*="dropdown"]') !== null,
                            parentNav: el.closest('nav') !== null,
                            type: 'nav_link'
                        });
                    }
                });
                
                // Strategy 2: Find elements with hover-related classes
                document.querySelectorAll('[class*="hover"], [class*="dropdown"], [class*="menu"]').forEach(el => {
                    if (el.tagName !== 'STYLE' && el.tagName !== 'SCRIPT') {
                        const key = el.outerHTML.substring(0, 100);
                        if (!seen.has(key)) {
                            seen.add(key);
                            hoverableElements.push({
                                selector: getUniqueSelector(el),
                                tag: el.tagName.toLowerCase(),
                                text: el.textContent?.trim().substring(0, 100) || '',
                                hasDropdown: true,
                                type: 'hover_class'
                            });
                        }
                    }
                });
                
                // Strategy 3: Find images that might have overlays
                document.querySelectorAll('img, [class*="card"], [class*="product"], [class*="gallery"]').forEach(el => {
                    const parent = el.parentElement;
                    if (parent && parent.children.length > 1) {
                        const key = el.outerHTML.substring(0, 100);
                        if (!seen.has(key)) {
                            seen.add(key);
                            hoverableElements.push({
                                selector: getUniqueSelector(el),
                                tag: el.tagName.toLowerCase(),
                                text: el.alt || el.title || '',
                                type: 'image_overlay'
                            });
                        }
                    }
                });
                
                // Helper function to generate unique selector
                function getUniqueSelector(el) {
                    if (el.id) return '#' + el.id;
                    
                    let path = [];
                    while (el && el.nodeType === Node.ELEMENT_NODE) {
                        let selector = el.tagName.toLowerCase();
                        if (el.id) {
                            selector = '#' + el.id;
                            path.unshift(selector);
                            break;
                        }
                        if (el.className && typeof el.className === 'string') {
                            const classes = el.className.trim().split(/\\s+/).filter(c => c && !c.includes(':'));
                            if (classes.length > 0) {
                                selector += '.' + classes.slice(0, 2).join('.');
                            }
                        }
                        
                        let sibling = el;
                        let nth = 1;
                        while (sibling = sibling.previousElementSibling) {
                            if (sibling.tagName === el.tagName) nth++;
                        }
                        if (nth > 1) selector += ':nth-of-type(' + nth + ')';
                        
                        path.unshift(selector);
                        el = el.parentElement;
                        
                        if (path.length > 4) break;
                    }
                    return path.join(' > ');
                }
                
                return hoverableElements.slice(0, 50);
            }
        ''')
        
        return hover_elements
    
    async def find_popup_triggers(self) -> List[Dict[str, Any]]:
        """
        Find elements that might trigger popups or modals.
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        popup_triggers = await self.page.evaluate('''
            () => {
                const triggers = [];
                const seen = new Set();
                
                // Find buttons and links that might trigger popups
                const selectors = [
                    'button',
                    'a[href*="javascript"]',
                    'a[href="#"]',
                    '[class*="modal"]',
                    '[class*="popup"]',
                    '[class*="dialog"]',
                    '[data-toggle]',
                    '[data-modal]',
                    '[onclick]',
                    'a[target="_blank"]'
                ];
                
                selectors.forEach(sel => {
                    document.querySelectorAll(sel).forEach(el => {
                        if (el.offsetParent !== null) { // Visible elements only
                            const key = el.outerHTML.substring(0, 100);
                            if (!seen.has(key)) {
                                seen.add(key);
                                triggers.push({
                                    selector: getUniqueSelector(el),
                                    tag: el.tagName.toLowerCase(),
                                    text: el.textContent?.trim().substring(0, 100) || '',
                                    href: el.href || null,
                                    hasOnClick: el.hasAttribute('onclick'),
                                    dataAttributes: getDataAttributes(el),
                                    type: 'popup_trigger'
                                });
                            }
                        }
                    });
                });
                
                function getUniqueSelector(el) {
                    if (el.id) return '#' + el.id;
                    
                    let path = [];
                    while (el && el.nodeType === Node.ELEMENT_NODE) {
                        let selector = el.tagName.toLowerCase();
                        if (el.id) {
                            selector = '#' + el.id;
                            path.unshift(selector);
                            break;
                        }
                        if (el.className && typeof el.className === 'string') {
                            const classes = el.className.trim().split(/\\s+/).filter(c => c && !c.includes(':'));
                            if (classes.length > 0) {
                                selector += '.' + classes.slice(0, 2).join('.');
                            }
                        }
                        
                        path.unshift(selector);
                        el = el.parentElement;
                        
                        if (path.length > 4) break;
                    }
                    return path.join(' > ');
                }
                
                function getDataAttributes(el) {
                    const data = {};
                    Array.from(el.attributes).forEach(attr => {
                        if (attr.name.startsWith('data-')) {
                            data[attr.name] = attr.value;
                        }
                    });
                    return data;
                }
                
                return triggers.slice(0, 30);
            }
        ''')
        
        return popup_triggers
    
    async def simulate_hover(self, selector: str) -> Dict[str, Any]:
        """
        Hover over an element and capture any changes.
        Returns information about revealed content.
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        result = {
            'selector': selector,
            'success': False,
            'revealed_elements': [],
            'dropdown_links': []
        }
        
        try:
            # Get DOM state before hover
            before_state = await self._get_visible_elements_count()
            
            # Perform hover
            element = await self.page.query_selector(selector)
            if element:
                try:
                    await element.hover(timeout=2000)
                    await self.page.wait_for_timeout(500)  # Wait for animations
                except Exception as hover_err:
                    # Ignore hover errors (element might be covered or not visible)
                    pass
                
                # Get DOM state after hover
                after_state = await self._get_visible_elements_count()
                
                # Find newly revealed dropdown links
                dropdown_links = await self.page.evaluate('''
                    (selector) => {
                        const links = [];
                        // Look for visible dropdown menus near the hovered element
                        document.querySelectorAll('[class*="dropdown"], [class*="submenu"], [class*="menu"]').forEach(menu => {
                            const style = window.getComputedStyle(menu);
                            if (style.display !== 'none' && style.visibility !== 'hidden' && style.opacity !== '0') {
                                menu.querySelectorAll('a').forEach(link => {
                                    if (link.offsetParent !== null) {
                                        links.push({
                                            text: link.textContent?.trim() || '',
                                            href: link.href || ''
                                        });
                                    }
                                });
                            }
                        });
                        return links.slice(0, 20);
                    }
                ''', selector)
                
                result['success'] = True
                result['revealed_elements'] = after_state - before_state
                result['dropdown_links'] = dropdown_links
                
                # Move mouse away to reset state
                await self.page.mouse.move(0, 0)
                await self.page.wait_for_timeout(300)
                
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    async def simulate_click_and_detect_popup(self, selector: str) -> Dict[str, Any]:
        """
        Click an element and detect if a popup/modal appears.
        Returns information about any popup that was triggered.
        """
        if not self.page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        result = {
            'selector': selector,
            'success': False,
            'popup_detected': False,
            'popup_title': None,
            'popup_content': None,
            'action_buttons': []
        }
        
        try:
            # Store current URL
            before_url = self.page.url
            
            # Click the element
            await self.page.click(selector, timeout=5000)
            await self.page.wait_for_timeout(1000)  # Wait for popup to appear
            
            # Check for modal/popup elements
            popup_info = await self.page.evaluate('''
                () => {
                    const popupSelectors = [
                        '[role="dialog"]',
                        '[class*="modal"]',
                        '[class*="popup"]',
                        '[class*="dialog"]',
                        '[class*="overlay"]'
                    ];
                    
                    for (const sel of popupSelectors) {
                        const popup = document.querySelector(sel);
                        if (popup && popup.offsetParent !== null) {
                            const style = window.getComputedStyle(popup);
                            if (style.display !== 'none' && style.visibility !== 'hidden') {
                                // Find title
                                const titleEl = popup.querySelector('h1, h2, h3, h4, [class*="title"], [class*="header"]');
                                const title = titleEl?.textContent?.trim() || '';
                                
                                // Find content
                                const contentEl = popup.querySelector('[class*="content"], [class*="body"], p');
                                const content = contentEl?.textContent?.trim().substring(0, 200) || '';
                                
                                // Find buttons
                                const buttons = Array.from(popup.querySelectorAll('button, a[class*="button"], [class*="btn"]'))
                                    .map(btn => btn.textContent?.trim())
                                    .filter(text => text);
                                
                                return {
                                    detected: true,
                                    title: title,
                                    content: content,
                                    buttons: buttons
                                };
                            }
                        }
                    }
                    return { detected: false };
                }
            ''')
            
            result['success'] = True
            result['popup_detected'] = popup_info['detected']
            
            if popup_info['detected']:
                result['popup_title'] = popup_info.get('title')
                result['popup_content'] = popup_info.get('content')
                result['action_buttons'] = popup_info.get('buttons', [])
            
            # Check if URL changed (external link)
            after_url = self.page.url
            if after_url != before_url:
                result['url_changed'] = True
                result['new_url'] = after_url
            
            # Try to close popup if detected
            try:
                close_button = await self.page.query_selector('[class*="close"], [aria-label*="close"], button:has-text("Cancel"), button:has-text("Close")')
                if close_button:
                    await close_button.click()
                    await self.page.wait_for_timeout(500)
            except:
                pass
            
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    async def _get_visible_elements_count(self) -> int:
        """Get count of visible elements on the page."""
        count = await self.page.evaluate('''
            () => {
                return document.querySelectorAll('*').length;
            }
        ''')
        return count
    
    async def take_screenshot(self, path: str):
        """Take a screenshot of the current page."""
        if self.page:
            await self.page.screenshot(path=path, full_page=True)
