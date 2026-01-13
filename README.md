# PDF QA Agent with LangChain

An intelligent RAG (Retrieval-Augmented Generation) system for question-answering on PDF documents. The project was developed in Russian, and the user interface is in Russian.

## 🌟 Features

- **📄 Multi-format PDF Support**
  - Text-based PDF extraction using `pypdf`
  - Scanned PDF processing with OCR (PaddleOCR/EasyOCR)
  - Automatic format detection

- **🧠 Intelligent Q&A**
  - Vector-based semantic search
  - Context-aware responses using GPT-4
  - Conversation memory for multi-turn dialogues

- **🎨 Beautiful Web Interface**
  - Modern Streamlit-based UI (interface in Russian)
  - Progress indicators during PDF processing
  - Source citations for answers
  - Real-time chat interface

- **⚡ Powered by LangChain**
  - RAG pipeline implementation
  - FAISS vector store
  - Conversational retrieval chain

## 📋 Requirements

- Python 3.8+
- OpenAI API key

## 🚀 Quick Start

### 1. Installation

```bash
pip install -r requirements.txt
```

Or minimal installation:
```bash
pip install langchain langchain-openai langchain-community langchain-classic faiss-cpu openai python-dotenv streamlit pypdf pypdfium2 easyocr
```

### 2. Configuration

Create a `.env` file in the `task5` directory:

```env
OPENAI_API_KEY=your_api_key_here
```

### 3. Run the Application

**Web Interface (Recommended):**
```bash
cd task5
streamlit run app.py
```

**Command Line:**
```bash
python pdf_qa_agent.py path/to/document.pdf
```

## 📁 Project Structure

```
task5/
├── pdf_loader.py          # PDF text extraction (text-based + OCR)
├── pdf_qa_agent.py        # Core RAG agent (LangChain)
├── app.py                 # Streamlit web interface (Russian UI)
├── requirements.txt       # Python dependencies
├── README.md              # This file
├── QUICK_START.md         # Quick start guide (Russian)
├── USAGE.md               # Usage instructions (Russian)
└── TASK_ANALYSIS.md       # Task analysis (Russian)
```

## 💻 Usage Examples

### Web Interface

1. Launch `streamlit run app.py`
2. Upload a PDF file through the interface
3. Ask questions about the document
4. Receive answers with source citations

### Programmatic Usage

```python
from pdf_qa_agent import PDFQAAgent

# Initialize agent
agent = PDFQAAgent()

# Load PDF document
agent.load_pdf("document.pdf")

# Ask questions
result = agent.ask("What is the main topic of this document?")
print(result["answer"])
print(result["sources"])  # Source fragments used
```

## 🔧 Architecture

```
PDF Document
    ↓
[Text Extraction]
  - Text-based PDF → pypdf
  - Scanned PDF → OCR (PaddleOCR/EasyOCR)
    ↓
[Text Processing]
  - Chunking (RecursiveCharacterTextSplitter)
  - Embeddings (OpenAI embeddings)
    ↓
[Vector Store]
  - FAISS index
  - Semantic search
    ↓
[LangChain RAG Chain]
  - Retrieval: Find relevant chunks
  - Augmentation: Add context to query
  - Generation: Generate answer via GPT-4
    ↓
[Response with Sources]
```

## 📊 Supported PDF Types

1. **Text-based PDF**
   - Fast extraction using `pypdf`
   - Preserves document structure

2. **Scanned PDF**
   - OCR processing (PaddleOCR or EasyOCR)
   - Slower but handles images

## 💰 Cost Estimation

- OpenAI Embeddings: ~$0.0001 per 1K tokens
- GPT-4o: ~$0.005 per 1K input tokens, ~$0.015 per 1K output tokens

For a 10-page document and several questions: approximately $0.01-0.05.

## 🛠️ Technologies Used

- **LangChain** - RAG framework
- **OpenAI GPT-4** - Language model
- **FAISS** - Vector database
- **Streamlit** - Web interface
- **pypdf** - PDF text extraction
- **PaddleOCR/EasyOCR** - OCR for scanned documents

## 📝 Notes

- The user interface is in Russian as the project was originally developed for a Russian-speaking audience
- All code comments and documentation files (except this README) are in Russian
- The system supports both Russian and English text in PDFs

## 🤝 Contributing

This is an educational project. Feel free to fork and modify for your needs.

## 📄 License

This project is provided as-is for educational purposes.

## 🙏 Acknowledgments

- Built with LangChain framework
- Uses OpenAI GPT-4 for language understanding
- OCR capabilities provided by PaddleOCR and EasyOCR
