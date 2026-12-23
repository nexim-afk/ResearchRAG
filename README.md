# ResearchRAG

**An AI-Powered Research Assistant using Retrieval-Augmented Generation (RAG), OCR and Large Language Models.**

ResearchRAG helps users analyse research papers and documents by uploading PDF and PPTX files and asking questions in natural language. It retrieves relevant information from the uploaded documents and generates context-aware answers using AI.

## Project Demo

[![Watch ResearchRAG Demo](https://img.youtube.com/vi/iv--fEkga_M/0.jpg)](https://youtu.be/iv--fEkga_M)

[Watch the ResearchRAG Demo on YouTube](https://youtu.be/iv--fEkga_M)

## Live Demo

**[Open ResearchRAG Live Demo](https://away-convertible-channels-clouds.trycloudflare.com/documents/)**

*Note: This is a temporary demo link. The application is accessible only while the hosting computer and server are running.*

## Key Features

- **Document Upload:** Upload PDF and PPTX research documents.
- **Text Extraction:** Extract text from PDFs and PowerPoint files.
- **OCR Support:** Extract text from images using Tesseract OCR.
- **Semantic Search:** Find relevant document content using Sentence Transformers.
- **Intelligent Retrieval:** Retrieve and rerank relevant text chunks using ChromaDB and CrossEncoder.
- **AI-Powered Answers:** Generate context-aware responses using the Gemini API.
- **Source References:** Display document sources alongside generated answers.

## How It Works

1. Upload PDF or PPTX documents.
2. Extract text and process document content.
3. Split the extracted text into smaller chunks.
4. Generate embeddings using Sentence Transformers.
5. Store document embeddings in ChromaDB.
6. Retrieve relevant chunks based on the user's question.
7. Rerank retrieved results using CrossEncoder.
8. Generate an answer using the Gemini API.

## Tech Stack

- **Language:** Python
- **Backend:** Django
- **Frontend:** HTML, CSS
- **LLM:** Google Gemini API
- **Embeddings:** Sentence Transformers
- **Vector Database:** ChromaDB
- **Reranking:** CrossEncoder
- **Document Processing:** PyPDF, python-pptx
- **OCR:** Tesseract, Pillow

## Installation and Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/nexim-afk/ResearchRAG.git
   cd ResearchRAG
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root and add your API credentials:

   ```env
   GEMINI_API_KEY=your_gemini_api_key
   DJANGO_SECRET_KEY=your_django_secret_key
   ```

5. Run database migrations:

   ```bash
   python manage.py migrate
   ```

6. Start the development server:

   ```bash
   python manage.py runserver
   ```

7. Open the application at:

   `http://127.0.0.1:8000/documents/`

**Note:** Tesseract OCR must also be installed and configured for OCR functionality.

## Project Structure

- `config/` – Django project configuration
- `documents/` – Document processing, retrieval and application logic
- `manage.py` – Django management utility
- `requirements.txt` – Python dependencies

## Limitations

- Large documents may take longer to process.
- Multi-document retrieval may not always be consistent.
- OCR accuracy depends on image quality.
- Scanned PDF text extraction is limited.
- Gemini API availability and usage limits may affect    responses.

## Security

API keys and sensitive environment variables are stored in `.env` and are not included in the repository.

---

**ResearchRAG – Making research document analysis easier with AI.**