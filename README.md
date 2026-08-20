# 📚 Multi-Format AI Document Assistant

An AI-powered document question-answering system that allows users to upload multiple document formats and ask questions based on their content.

The application uses **Retrieval-Augmented Generation (RAG)** with **FAISS**, **Sentence Transformers**, and a locally running **Qwen 2.5 1.5B Instruct** model through **llama.cpp**.

---

## 🚀 Features

- Upload multiple documents at the same time
- Support for PDF, DOCX, TXT, XLSX, XLS, CSV and PPTX
- Document text extraction
- OCR fallback for scanned/image-based documents
- Intelligent text chunking
- Sentence-transformer embeddings
- FAISS vector similarity search
- Hybrid semantic + keyword retrieval
- Retrieval-Augmented Generation (RAG)
- Local Qwen LLM inference
- No paid API key required
- Chat-style interface
- Multiple questions in one session
- Relevant source content display
- Multi-document question answering
- One-click startup using `start_ai.bat`

---

# 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web interface |
| Sentence Transformers | Text embeddings |
| FAISS | Vector similarity search |
| Qwen 2.5 1.5B Instruct | Local language model |
| llama.cpp | Local LLM inference |
| PyPDF | PDF processing |
| python-docx | DOCX processing |
| Pandas | Data processing |
| OpenPyXL | Excel processing |
| python-pptx | PowerPoint processing |
| NumPy | Numerical operations |

---

# 🧠 System Architecture

```text
                         USER
                           │
                           ▼
                  ┌─────────────────┐
                  │  Streamlit UI   │
                  └────────┬────────┘
                           │
                           ▼
                    Upload Documents
                           │
                           ▼
                  ┌─────────────────┐
                  │  File Reader    │
                  └────────┬────────┘
                           │
                           ▼
                   Extracted Text
                           │
                           ▼
                  ┌─────────────────┐
                  │  Text Chunker   │
                  └────────┬────────┘
                           │
                           ▼
                      Text Chunks
                           │
                           ▼
              ┌─────────────────────────┐
              │ Sentence Transformer    │
              │    Embedding Model      │
              └────────────┬────────────┘
                           │
                           ▼
                    FAISS Vector Index
                           │
                           ▼
                     User Question
                           │
                           ▼
              ┌─────────────────────────┐
              │    Hybrid Retrieval     │
              │ Semantic + Keywords     │
              └────────────┬────────────┘
                           │
                           ▼
                    Relevant Chunks
                           │
                           ▼
              ┌─────────────────────────┐
              │   Qwen 2.5 1.5B         │
              │      Local LLM          │
              └────────────┬────────────┘
                           │
                           ▼
                         Answer


# Executable command : start_ai.bat  in virtual env 