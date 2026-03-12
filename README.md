# 🚀 Doc Agent: Multi-Agent AI Document Generator

Doc Agent is a multi-agent AI system that automatically generates professional documents from a single prompt.
It uses LangGraph, Flask, and LLMs (Llama 3.3 / Gemini) to research, write, and format reports into DOCX, PDF, or TXT files.


## Features
- Multi-agent workflow using LangGraph
- Parallel section writing
- Web research with Tavily
- Automatic DOCX, PDF, and TXT generation
- Professional formatting with tables and headings
- Flask-based web interface

## Workflow
1. **Router Node** decides whether research is needed  
2. **Research Node** collects web evidence  
3. **Orchestrator Node** creates the document plan  
4. **Worker Nodes** write sections in parallel  
5. **Merge Node** combines all sections  
6. **Builder Node** exports DOCX, PDF, or TXT  

## 💻 Tech Stack
* **Backend:** Python, Flask
* **AI & Orchestration:** LangChain, LangGraph
* **Language Models:** * `llama-3.3-70b-versatile` (via Groq) for heavy, high-speed writing.
    * `gemini-2.5-flash` (via Google GenAI) for fast planning and structured JSON routing.
* **Tools & APIs:** Tavily API (Search), `python-docx` (Word processing), `comtypes` (PDF conversion).
* **Frontend:** HTML5, CSS3, JavaScript (Fetch API).

## Run
```bash
pip install -r requirements.txt
python app.py

Set Up Environment Variables
GROQ_API_KEY=your_groq_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here

Output
.docx
.pdf
.txt

📂 Project Structure

Doc-Agent/
├── app.py                   # Flask server entry point
├── src/                     # Source code module
│   ├── config.py            # API key and LLM initialization
│   ├── schemas.py           # Pydantic data models & Graph State
│   ├── prompts.py           # System instructions for agents
│   ├── tools.py             # Docx/PDF/TXT builders
│   ├── nodes.py             # LangGraph node logic
│   └── graph.py             # State graph compilation
├── static/                  # Frontend assets
│   ├── style.css            # Glassmorphism styling
│   └── script.js            # Client-side blob handling & UI logic
└── templates/               
    └── index.html           # Main web interface