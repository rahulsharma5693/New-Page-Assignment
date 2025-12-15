"""
Gherkin test scenario generator module.
Uses Groq LLM to generate BDD-style Gherkin test scenarios.
"""

import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from groq import Groq
from src.config import GROQ_API_KEY, GROQ_MODEL, OUTPUT_DIR
from src.schemas import HoverElement, PopupElement, GherkinScenario


class GherkinGenerator:
    """
    Generates Gherkin-style BDD test scenarios using Groq LLM.
    Takes analyzed page elements and creates well-formatted .feature files.
    """
    
    def __init__(self):
        if not GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not set. Please add it to your .env file.")
        
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = GROQ_MODEL
    
    def _create_hover_prompt(self, url: str, hover_info: Dict[str, Any]) -> str:
        """Create a prompt for generating hover-related test scenarios."""
        menu_structure = hover_info.get('menu_structure', [])
        detected_elements = hover_info.get('detected_hover_elements', [])
        
        prompt = f"""You are a QA automation expert specializing in BDD (Behavior-Driven Development) testing.

Generate Gherkin test scenarios for hover interactions on this webpage:
URL: {url}

The following hover-interactive elements were detected:

NAVIGATION MENU STRUCTURE:
{self._format_menu_structure(menu_structure)}

DETECTED HOVER ELEMENTS:
{self._format_hover_elements(detected_elements)}

REQUIREMENTS:
1. Generate proper Gherkin syntax with Feature, Scenario, Given, When, Then, And steps
2. Each scenario should test a specific hover interaction
3. Focus on navigation menus with dropdown items
4. Include verification steps for URL changes after clicking dropdown items
5. Use descriptive, human-readable step definitions
6. Follow this format exactly:

Feature: [Feature name describing what is being tested]

  Scenario: [Descriptive scenario name]
    Given the user is on the "[URL]" page
    When the user hovers over the [element description]
    And [additional steps if needed]
    Then [expected outcome]

Generate 2-5 realistic test scenarios based on the detected elements. Do not include any explanations, just the Gherkin code.
"""
        return prompt
    
    def _create_popup_prompt(self, url: str, popup_info: Dict[str, Any]) -> str:
        """Create a prompt for generating popup-related test scenarios."""
        triggers = popup_info.get('popup_triggers', [])
        confirmation_triggers = popup_info.get('confirmation_triggers', [])
        
        prompt = f"""You are a QA automation expert specializing in BDD (Behavior-Driven Development) testing.

Generate Gherkin test scenarios for popup/modal interactions on this webpage:
URL: {url}

The following popup triggers were detected:

POPUP TRIGGER ELEMENTS:
{self._format_popup_triggers(triggers)}

EXTERNAL LINKS (may show confirmation popups):
{self._format_external_links(confirmation_triggers)}

REQUIREMENTS:
1. Generate proper Gherkin syntax with Feature, Scenario, Given, When, Then, And steps
2. Each scenario should test a specific popup interaction
3. Include scenarios for:
   - Clicking a button that opens a popup
   - Verifying popup title and content
   - Testing cancel/close button behavior
   - Testing continue/confirm button behavior
4. Use descriptive, human-readable step definitions
5. Follow this format exactly:

Feature: [Feature name describing what is being tested]

  Scenario: [Descriptive scenario name]
    Given the user is on the "[URL]" page
    When the user clicks the "[button/link text]" button
    Then a pop-up should appear with the title "[popup title]"
    And [additional verification steps]

Generate 2-5 realistic test scenarios based on the detected elements. Do not include any explanations, just the Gherkin code.
"""
        return prompt
    
    def _format_menu_structure(self, menus: List[Dict[str, Any]]) -> str:
        """Format menu structure for the prompt."""
        if not menus:
            return "No menu structure detected"
        
        formatted = []
        for menu in menus[:10]:  # Limit items
            text = menu.get('text', 'Unknown')
            has_submenu = menu.get('hasSubmenu', False)
            submenu_items = menu.get('submenuItems', [])
            
            item_str = f"- Menu: '{text}'"
            if has_submenu and submenu_items:
                item_str += f"\n  Dropdown items: {[item.get('text', '') for item in submenu_items[:5]]}"
            formatted.append(item_str)
        
        return '\n'.join(formatted)
    
    def _format_hover_elements(self, elements: List[Dict[str, Any]]) -> str:
        """Format detected hover elements for the prompt."""
        if not elements:
            return "No additional hover elements detected"
        
        formatted = []
        for el in elements[:10]:
            text = el.get('trigger_text', 'Unknown')
            links = el.get('dropdown_links', [])
            
            item_str = f"- Hover trigger: '{text}'"
            if links:
                item_str += f"\n  Revealed links: {[link.get('text', '') for link in links[:5]]}"
            formatted.append(item_str)
        
        return '\n'.join(formatted)
    
    def _format_popup_triggers(self, triggers: List[Dict[str, Any]]) -> str:
        """Format popup triggers for the prompt."""
        if not triggers:
            return "No popup triggers detected"
        
        formatted = []
        for trigger in triggers[:10]:
            text = trigger.get('text', 'Unknown')
            tag = trigger.get('tag', 'element')
            formatted.append(f"- {tag.upper()}: '{text}'")
        
        return '\n'.join(formatted)
    
    def _format_external_links(self, links: List[Dict[str, Any]]) -> str:
        """Format external links for the prompt."""
        if not links:
            return "No external links detected"
        
        formatted = []
        for link in links[:10]:
            text = link.get('text', 'Unknown')
            href = link.get('href', '')
            formatted.append(f"- Link: '{text}' -> {href}")
        
        return '\n'.join(formatted)
    
    async def generate_hover_scenarios(self, url: str, hover_info: Dict[str, Any]) -> str:
        """Generate Gherkin scenarios for hover elements."""
        prompt = self._create_hover_prompt(url, hover_info)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a Gherkin/BDD test scenario generator. Output only valid Gherkin syntax without any additional text or explanations."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"# Error generating hover scenarios: {str(e)}"
    
    async def generate_popup_scenarios(self, url: str, popup_info: Dict[str, Any]) -> str:
        """Generate Gherkin scenarios for popup elements."""
        prompt = self._create_popup_prompt(url, popup_info)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a Gherkin/BDD test scenario generator. Output only valid Gherkin syntax without any additional text or explanations."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"# Error generating popup scenarios: {str(e)}"
    
    async def generate_all_scenarios(
        self, 
        url: str, 
        hover_info: Dict[str, Any], 
        popup_info: Dict[str, Any],
        include_hover: bool = True,
        include_popup: bool = True
    ) -> str:
        """Generate all Gherkin scenarios for a URL."""
        scenarios = []
        
        # Header comment
        scenarios.append(f"# Auto-generated BDD Test Scenarios")
        scenarios.append(f"# URL: {url}")
        scenarios.append(f"# Generated: {datetime.now().isoformat()}")
        scenarios.append("")
        
        if include_hover and (hover_info.get('menu_structure') or hover_info.get('detected_hover_elements')):
            hover_scenarios = await self.generate_hover_scenarios(url, hover_info)
            scenarios.append(hover_scenarios)
            scenarios.append("")
        
        if include_popup and (popup_info.get('popup_triggers') or popup_info.get('confirmation_triggers')):
            popup_scenarios = await self.generate_popup_scenarios(url, popup_info)
            scenarios.append(popup_scenarios)
        
        return '\n'.join(scenarios)
    
    def save_to_file(self, content: str, filename: Optional[str] = None) -> str:
        """Save Gherkin content to a .feature file."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"hover_tests_{timestamp}.feature"
        
        if not filename.endswith('.feature'):
            filename += '.feature'
        
        filepath = OUTPUT_DIR / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return str(filepath)
    
    def count_scenarios(self, content: str) -> int:
        """Count the number of scenarios in Gherkin content."""
        return content.lower().count('scenario:')
