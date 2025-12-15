"""
DOM Analyzer module.
Parses page structure and identifies interactive elements.
"""

from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
from src.schemas import DetectedElement, ElementType


class DOMAnalyzer:
    """
    Analyzes DOM structure to identify interactive elements.
    Uses BeautifulSoup for HTML parsing and analysis.
    """
    
    def __init__(self, html_content: str):
        self.soup = BeautifulSoup(html_content, 'lxml')
        self._remove_non_content_elements()
    
    def _remove_non_content_elements(self):
        """Remove script, style, and other non-content elements."""
        for element in self.soup(['script', 'style', 'meta', 'link', 'noscript']):
            element.decompose()
    
    def get_page_title(self) -> Optional[str]:
        """Get the page title."""
        title_tag = self.soup.find('title')
        return title_tag.get_text(strip=True) if title_tag else None
    
    def find_navigation_menus(self) -> List[Dict[str, Any]]:
        """
        Find navigation menus that likely have hover interactions.
        """
        nav_elements = []
        
        # Find nav elements
        for nav in self.soup.find_all(['nav', 'header']):
            links = nav.find_all('a')
            for link in links:
                # Check if this link might have a dropdown
                parent = link.parent
                has_dropdown_indicators = False
                
                # Check class names for dropdown indicators
                link_classes = ' '.join(link.get('class', []))
                parent_classes = ' '.join(parent.get('class', []) if parent else [])
                
                dropdown_keywords = ['dropdown', 'menu', 'nav', 'submenu', 'expand']
                for keyword in dropdown_keywords:
                    if keyword in link_classes.lower() or keyword in parent_classes.lower():
                        has_dropdown_indicators = True
                        break
                
                # Check for nested ul/li structures (common dropdown pattern)
                if link.find_parent('li') and link.find_parent('li').find('ul'):
                    has_dropdown_indicators = True
                
                nav_elements.append({
                    'tag': 'a',
                    'text': link.get_text(strip=True)[:100],
                    'href': link.get('href', ''),
                    'classes': link.get('class', []),
                    'has_dropdown_indicators': has_dropdown_indicators,
                    'type': ElementType.HOVER_MENU
                })
        
        return nav_elements
    
    def find_dropdown_elements(self) -> List[Dict[str, Any]]:
        """
        Find elements that contain dropdown menus.
        """
        dropdowns = []
        
        # CSS class-based detection
        dropdown_selectors = [
            '[class*="dropdown"]',
            '[class*="menu"]',
            '[class*="submenu"]',
            '[data-toggle="dropdown"]'
        ]
        
        for selector in dropdown_selectors:
            for element in self.soup.select(selector):
                if element.name not in ['script', 'style']:
                    text = element.get_text(strip=True)[:100]
                    if text:  # Only include elements with visible text
                        dropdowns.append({
                            'tag': element.name,
                            'text': text,
                            'classes': element.get('class', []),
                            'type': ElementType.HOVER_DROPDOWN
                        })
        
        return dropdowns
    
    def find_tooltip_elements(self) -> List[Dict[str, Any]]:
        """
        Find elements that might have tooltips.
        """
        tooltips = []
        
        # Elements with title attribute
        for element in self.soup.find_all(title=True):
            if element.name not in ['script', 'style', 'html', 'head']:
                tooltips.append({
                    'tag': element.name,
                    'text': element.get_text(strip=True)[:50],
                    'title': element.get('title', ''),
                    'type': ElementType.HOVER_TOOLTIP
                })
        
        # Elements with tooltip-related classes
        for element in self.soup.select('[class*="tooltip"], [data-tooltip]'):
            tooltips.append({
                'tag': element.name,
                'text': element.get_text(strip=True)[:50],
                'classes': element.get('class', []),
                'type': ElementType.HOVER_TOOLTIP
            })
        
        return tooltips
    
    def find_image_overlay_elements(self) -> List[Dict[str, Any]]:
        """
        Find images that might have overlay content on hover.
        """
        overlays = []
        
        # Find images within containers that have siblings
        for img in self.soup.find_all('img'):
            parent = img.parent
            if parent and len(parent.find_all()) > 1:
                # Check for overlay-related classes
                parent_classes = ' '.join(parent.get('class', []))
                if any(keyword in parent_classes.lower() for keyword in ['card', 'product', 'gallery', 'overlay', 'hover']):
                    overlays.append({
                        'tag': 'img',
                        'alt': img.get('alt', ''),
                        'src': img.get('src', ''),
                        'parent_classes': parent.get('class', []),
                        'type': ElementType.HOVER_IMAGE_OVERLAY
                    })
        
        return overlays
    
    def find_popup_triggers(self) -> List[Dict[str, Any]]:
        """
        Find buttons and links that might trigger popups/modals.
        """
        triggers = []
        
        # Find buttons and links with modal/popup indicators
        for element in self.soup.find_all(['button', 'a']):
            element_classes = ' '.join(element.get('class', []))
            element_text = element.get_text(strip=True).lower()
            
            is_popup_trigger = False
            trigger_reason = None
            
            # Check for modal-related attributes
            if element.get('data-toggle') or element.get('data-modal') or element.get('data-popup'):
                is_popup_trigger = True
                trigger_reason = 'data_attribute'
            
            # Check for modal-related classes
            elif any(keyword in element_classes.lower() for keyword in ['modal', 'popup', 'dialog', 'overlay']):
                is_popup_trigger = True
                trigger_reason = 'class_name'
            
            # Check for external links (might show confirmation popup)
            elif element.name == 'a' and element.get('target') == '_blank':
                is_popup_trigger = True
                trigger_reason = 'external_link'
            
            # Check for JavaScript onclick
            elif element.get('onclick'):
                is_popup_trigger = True
                trigger_reason = 'onclick_handler'
            
            # Check for common popup trigger text
            elif any(keyword in element_text for keyword in ['learn more', 'view', 'open', 'show', 'expand']):
                is_popup_trigger = True
                trigger_reason = 'text_content'
            
            if is_popup_trigger:
                triggers.append({
                    'tag': element.name,
                    'text': element.get_text(strip=True)[:100],
                    'href': element.get('href', ''),
                    'classes': element.get('class', []),
                    'trigger_reason': trigger_reason,
                    'type': ElementType.POPUP_MODAL
                })
        
        return triggers
    
    def find_interactive_buttons(self) -> List[Dict[str, Any]]:
        """
        Find all interactive button elements.
        """
        buttons = []
        
        for element in self.soup.find_all(['button', 'input[type="button"]', 'input[type="submit"]']):
            buttons.append({
                'tag': element.name,
                'text': element.get_text(strip=True)[:100] or element.get('value', ''),
                'classes': element.get('class', []),
                'type': ElementType.BUTTON
            })
        
        # Also find links styled as buttons
        for element in self.soup.select('[class*="btn"], [class*="button"]'):
            if element.name == 'a':
                buttons.append({
                    'tag': 'a',
                    'text': element.get_text(strip=True)[:100],
                    'href': element.get('href', ''),
                    'classes': element.get('class', []),
                    'type': ElementType.BUTTON
                })
        
        return buttons
    
    def analyze_all(self) -> Dict[str, Any]:
        """
        Perform comprehensive DOM analysis.
        Returns all detected interactive elements.
        """
        return {
            'page_title': self.get_page_title(),
            'navigation_menus': self.find_navigation_menus(),
            'dropdown_elements': self.find_dropdown_elements(),
            'tooltip_elements': self.find_tooltip_elements(),
            'image_overlays': self.find_image_overlay_elements(),
            'popup_triggers': self.find_popup_triggers(),
            'buttons': self.find_interactive_buttons()
        }
