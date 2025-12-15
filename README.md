# AI-Based BDD Test Generator 🧪

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://python.org)
[![Playwright](https://img.shields.io/badge/Playwright-1.49-green.svg)](https://playwright.dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-teal.svg)](https://fastapi.tiangolo.com)
[![Groq](https://img.shields.io/badge/LLM-Groq-purple.svg)](https://groq.com)

An AI-powered automation solution that dynamically generates **Gherkin-style BDD test scenarios** for websites containing hover elements and popups.

## 🎯 Features

- **Dynamic Detection**: Automatically detects hoverable elements across the given page (not limited to menus)
- **Popup Analysis**: Identifies popup/modal behaviors triggered by user actions
- **AI-Powered Generation**: Uses Groq LLM to generate well-formatted Gherkin scenarios
- **No Hardcoded Selectors**: Fully dynamic and autonomous - analyzes webpage structure at runtime
- **Multiple Interfaces**: REST API (FastAPI) and Web UI (Streamlit)

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         AI BDD Test Generator                        │
├─────────────┬─────────────┬─────────────┬─────────────┬─────────────┤
│   Browser   │     DOM     │    Hover    │    Popup    │   Gherkin   │
│ Automation  │  Analyzer   │  Detector   │  Detector   │  Generator  │
│ (Playwright)│(BeautifulSoup)│           │             │   (Groq)    │
└─────────────┴─────────────┴─────────────┴─────────────┴─────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    │                               │
              ┌─────┴─────┐                 ┌───────┴───────┐
              │  FastAPI  │                 │   Streamlit   │
              │  REST API │                 │    Web UI     │
              └───────────┘                 └───────────────┘
```

## 📋 Requirements

- Python 3.10+
- Groq API Key (get one at [console.groq.com](https://console.groq.com))

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/ai-bdd-test-generator.git
cd ai-bdd-test-generator
```

### 2. Create Virtual Environment

```bash
python -m venv .venv

# Windows
.\.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright Browsers

```bash
playwright install chromium
```

### 5. Configure Environment

```bash
# Copy the example environment file
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac

# Edit .env and add your Groq API key
GROQ_API_KEY=your_api_key_here
```

### 6. Run the Application

**Option A: REST API (FastAPI)**
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```
Access the API docs at: http://localhost:8000/docs

**Option B: Web UI (Streamlit)**
```bash
streamlit run ui/app.py
```
Access the UI at: http://localhost:8501

## 📖 Usage

### Using the REST API

**Analyze a URL:**
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.tivdak.com/patient-stories/"}'
```

**Generate Gherkin Tests:**
```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.tivdak.com/patient-stories/"}'
```

### Using the Web UI

1. Open http://localhost:8501 in your browser
2. Enter a URL or select from examples
3. Configure options (hover tests, popup tests)
4. Click "Generate Tests"
5. Download the generated .feature file

## 📁 Project Structure

```
ai-bdd-test-generator/
├── src/
│   ├── __init__.py           # Package initialization
│   ├── main.py               # FastAPI application
│   ├── schemas.py            # Pydantic models
│   ├── config.py             # Configuration management
│   ├── browser_automation.py # Playwright browser controller
│   ├── dom_analyzer.py       # BeautifulSoup DOM parser
│   ├── hover_detector.py     # Hover element detection
│   ├── popup_detector.py     # Popup/modal detection
│   └── gherkin_generator.py  # LLM-powered test generation
├── ui/
│   └── app.py                # Streamlit web interface
├── output/                   # Generated .feature files
├── requirements.txt          # Python dependencies
├── .env.example              # Example environment config
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

## 🧪 Example Output

### Input URL
`https://www.tivdak.com/patient-stories/`

### Generated Gherkin
```gherkin
Feature: Validate navigation menu functionality

  Scenario: Verify navigation from "Patient Stories" to "What is Tivdak" page
    Given the user is on the "https://www.tivdak.com/patient-stories/" page
    When the user hovers over the navigation menu "About Tivdak"
    And clicks the link "What is Tivdak?" from the dropdown
    Then the page URL should change to "https://www.tivdak.com/about-tivdak/"

Feature: Validate "Learn More" pop-up functionality

  Scenario: Verify the cancel button in the "You are now leaving tivdak.com" pop-up
    Given the user is on the "https://www.tivdak.com/patient-stories/" page
    When the user clicks the "Learn More" button
    Then a pop-up should appear with the title "You are now leaving tivdak.com"
    And the user clicks the "Cancel" button
    Then the pop-up should close and the user should remain on the same page
```

## 🔧 Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `GROQ_API_KEY` | Your Groq API key | Required |
| `GROQ_MODEL` | LLM model to use | `llama-3.3-70b-versatile` |
| `HEADLESS` | Run browser in headless mode | `true` |
| `BROWSER_TIMEOUT` | Browser timeout in ms | `30000` |

## 📝 Test URLs

The solution has been tested with the following URLs as specified in the requirements:

1. https://www.tivdak.com/patient-stories/
2. https://www.nike.com/in/
3. https://www.apple.com/in/

## 🛠️ Technical Stack

| Layer | Technology |
|-------|------------|
| Browser Automation | Playwright |
| HTML Parsing | BeautifulSoup, lxml |
| LLM Reasoning | Groq (LLaMA 3.3 70B) |
| Backend API | FastAPI |
| UI | Streamlit |
| Output Format | .feature files (Gherkin) |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Playwright](https://playwright.dev/) for browser automation
- [Groq](https://groq.com/) for lightning-fast LLM inference
- [FastAPI](https://fastapi.tiangolo.com/) for the REST API framework
- [Streamlit](https://streamlit.io/) for the web UI framework
- [Cucumber](https://cucumber.io/docs/gherkin/) for Gherkin BDD format reference
