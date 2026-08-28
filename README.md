# 🤖 Gemini AI Chatbot

An enterprise-grade, full-stack AI Chatbot application powered by **Google Gemini 3.5 Flash** (via Gemini 2.5 Flash engine with Pro, Flash 2.0, and 1.5 fallback models), featuring a modular **Flask** backend, an intelligent **NLP intent and conversation memory pipeline**, and a responsive **glassmorphic dark UI** with real-time SSE streaming and dynamic model switching.

---

## 🌟 Key Features

- **⚡ Gemini 3.5 / 2.5 Flash Primary LLM**: Ultra-fast, low-latency multimodal reasoning model with real-time streaming and dynamic fallback support for `gemini-2.0-flash`, `gemini-2.5-pro`, and `gemini-1.5-flash`.
- **🔄 Interactive Model Switcher**: Header dropdown pill allowing users to switch active AI models on-the-fly with live metadata badges.
- **🛡️ Multi-SDK Resiliency**: Automatic fallback between the modern `google-genai` client and `google-generativeai` with user-friendly error translations (quota limits, invalid keys, safety filters).
- **🌊 Real-Time SSE Streaming**: Token-by-token streaming using Server-Sent Events with stop-generation capabilities (`AbortController`).
- **🧠 Intelligent NLP Pipeline**:
  - **Intent Classification**: Automatically classifies `Coding`, `College FAQ`, `Logical Reasoning`, `Creative Writing`, and `Greeting`.
  - **Sliding-Window Memory**: Sliding token and turn window prevents context overflow while preserving active conversation context.
  - **College FAQ Knowledge Store**: Verified knowledge base for college programs (BCA, BBA, B.Com, MCA, MBA), timings, library, admissions, placements, and campus amenities.
- **🎨 Glassmorphic Dark UI**:
  - Model switcher dropdown in header.
  - Markdown rendering with GitHub flavor support.
  - Multi-language syntax highlighting with Prism.js (Python, JS, CSS, SQL, JSON, Bash).
  - One-click copy for code blocks and full assistant replies with toast notifications.
  - Session history storage (`localStorage`) with export to Markdown feature.
  - System prompt & hyperparameter customization modal (temperature, custom API key override).
- **🏗️ Clean Modular Architecture**: Strict separation of concerns across routes, services, schemas, models, utilities, and static assets.
- **🧪 Automated Test Suite**: Comprehensive pytest coverage for services, NLP routines, and API endpoints.

---

## 📁 Project Architecture

```
d:\Chatbot\
├── .env                          # Local environment variables (GEMINI_API_KEY, MODEL, etc.)
├── .env.example                  # Documented environment template
├── .gitignore                    # Git ignore file for venv, cache, credentials
├── requirements.txt              # Unified dependencies list
├── run.py                        # Primary application entry point
├── main.py                       # Universal entry point
├── README.md                     # Documentation & user guide
├── app/                          # Core application package
│   ├── __init__.py               # Flask application factory (create_app)
│   ├── config.py                 # Configuration & model alias resolver
│   ├── routes/                   # Modular route handlers (Flask Blueprints)
│   │   ├── __init__.py
│   │   ├── api_routes.py         # /api/chat, /api/chat/stream, /api/health, /api/models
│   │   └── web_routes.py         # Static asset & SPA entrypoint routes
│   ├── services/                 # Business logic & LLM pipeline
│   │   ├── __init__.py
│   │   ├── gemini_service.py     # Gemini client (google-genai + google-generativeai)
│   │   └── nlp_service.py        # Intent detection, memory window, prompt templates
│   ├── models/                   # Request/Response schemas & validation
│   │   ├── __init__.py
│   │   └── chat_models.py        # Pydantic data schemas
│   ├── schemas.py                # Backward-compatibility schema re-exporter
│   └── utils/                    # Shared utilities
│       ├── __init__.py
│       ├── logger.py             # Structured logging configuration
│       └── error_handlers.py     # Standardized JSON error response wrappers
├── static/                       # Frontend application
│   ├── index.html                # Modern semantic HTML5 interface
│   ├── style.css                 # Polished CSS design system
│   └── app.js                    # Frontend streaming, session management, UI state
└── tests/                        # Automated unit and integration test suite
    ├── __init__.py
    ├── test_gemini_service.py    # Gemini service & fallback tests
    ├── test_nlp_service.py       # Intent detection & memory pruning tests
    └── test_api_routes.py        # API endpoint validation & health check tests
```

---

## 🚀 Quick Start Guide

### 1. Install Dependencies
Make sure you have your virtual environment activated, then install the dependencies:
```powershell
pip install -r requirements.txt
```
*(or `.\venv\Scripts\pip.exe install -r requirements.txt`)*

### 2. Configure Environment Variables
Verify or update your `.env` file with your Google AI Studio API key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
PORT=8000
HOST=0.0.0.0
```

### 3. Start the Server
Run the Flask application with Python:
```powershell
python run.py
```
*(or `.\venv\Scripts\python.exe run.py`)*

### 4. Open in Browser
Navigate to:
```
http://localhost:8000
```

---

## 🧪 Running Automated Tests

Run the test suite using `pytest`:
```powershell
pytest tests/ -v
```
*(or `.\venv\Scripts\pytest.exe tests/ -v`)*

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Backend status, active model, and API key validation. |
| `GET` | `/api/models` | List of available Gemini models and presets. |
| `POST` | `/api/chat` | Synchronous JSON chat generation. |
| `POST` | `/api/chat/stream` | Server-Sent Events (SSE) real-time streaming endpoint. |
| `POST` | `/api/detect-intent` | NLP intent classification probe. |
| `GET` | `/` | Web application interface. |
