# 🏥 Medical AI Assistant

> An advanced **Agentic AI** medical assistant that analyzes PDFs, medical images, lab reports, and executes complex medical tasks using multi-agent orchestration.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.38-red.svg)
![LangChain](https://img.shields.io/badge/LangChain-0.2-green.svg)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-purple.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## 🌟 Features

- 📄 **PDF Analysis** - Extract and analyze medical reports, prescriptions, discharge summaries
- 🖼️ **Medical Image Analysis** - Interpret X-rays, MRIs, CT scans, skin lesions (GPT-4 Vision)
- 🔬 **Lab Report Interpretation** - Analyze blood work, CBC, BMP, lipid panels with reference ranges
- 💊 **Drug Interaction Checker** - Multi-medication interaction analysis with severity ratings
- 📚 **Medical Research (RAG)** - Evidence-based answers using vector database
- 🤖 **Agentic AI Orchestration** - Multi-agent system auto-routes tasks to specialists
- 🧠 **OCR Support** - Extract text from scanned documents and images
- 📊 **Analytics Dashboard** - Track all analyses and task history
- 💾 **DICOM Support** - Analyze medical imaging files (CT, MRI, X-rays)

---

## 🏗️ Architecture


python -m venv venv
venv\Scripts\activate

streamlit run app/main.py


medical-ai-assistant/
│
├── app/
│   ├── main.py                    # Streamlit entry point
│   ├── config.py                  # Configuration settings
│   │
│   ├── agents/                    # AI Agents
│   │   ├── orchestrator.py        # Main routing agent
│   │   ├── pdf_agent.py           # PDF analysis
│   │   ├── image_agent.py         # Medical image analysis
│   │   ├── lab_report_agent.py    # Lab report interpretation
│   │   ├── drug_agent.py          # Drug interaction checker
│   │   ├── research_agent.py      # Medical research (RAG)
│   │   └── task_agent.py          # General task executor
│   │
│   ├── tools/                     # Specialized tools
│   │   ├── pdf_tools.py           # PDF extraction
│   │   ├── image_tools.py         # Image processing
│   │   ├── ocr_tools.py           # OCR engines
│   │   └── file_tools.py          # File handling
│   │
│   ├── models/
│   │   ├── llm_manager.py         # LLM orchestration
│   │   └── embeddings.py          # Vector embeddings
│   │
│   ├── database/
│   │   ├── vector_store.py        # ChromaDB (RAG)
│   │   └── sql_store.py           # SQLite (history)
│   │
│   ├── services/
│   │   └── file_processor.py      # File upload handling
│   │
│   ├── ui/                        # Streamlit UI components
│   │   ├── chat_interface.py
│   │   ├── file_upload.py
│   │   ├── dashboard.py
│   │   └── sidebar.py
│   │
│   └── utils/
│       └── medical_prompts.py     # Medical-specific prompts
│
├── knowledge_base/                # Medical knowledge files
├── uploads/                       # Uploaded documents
├── outputs/                       # Generated reports
├── logs/                          # Application logs
├── tests/                         # Unit tests
│
├── .env                           # Environment variables
├── .gitignore                     # Git ignore rules
├── requirements.txt               # Python dependencies
├── run.py                         # Startup script
└── README.md                      # This file


