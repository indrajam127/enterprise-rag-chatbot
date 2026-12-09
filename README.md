# Enterprise Document AI Assistant – RAG Chatbot

An AI-powered document question-answering application that allows users to upload business documents and ask questions in natural language.

Instead of manually searching through lengthy documents, users can ask questions and receive answers based on the uploaded document content.

This project uses **Retrieval-Augmented Generation (RAG)** with Hugging Face embeddings, PostgreSQL with pgvector, Google Gemini, FastAPI, and Streamlit.

---

## 1. Project Overview

### What does this project do?

The Enterprise Document AI Assistant helps users interact with documents using Artificial Intelligence.

Users can:

- Upload PDF documents.
- Upload Word documents (`.docx`).
- Upload text files (`.txt`).
- Upload Markdown files (`.md`).
- Upload CSV files (`.csv`).
- Upload Excel files (`.xlsx`).
- Upload PowerPoint files (`.pptx`).
- Ask questions about uploaded documents.
- Receive AI-generated answers based on document content.
- View source document information used to generate answers.

### Example Use Case

Suppose a company uploads its employee policy document.

Users can ask:

- How many annual leave days are available?
- What are the company working hours?
- What is the work-from-home policy?
- When is the salary paid?

The chatbot retrieves relevant information from the uploaded document and generates an answer.

### Project Objective

The main objective is to make information stored in business documents easier to search, understand, and access using natural language.

---

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Frontend user interface |
| FastAPI | Backend API development |
| LangChain | Document processing and text splitting |
| Hugging Face | Local embedding generation |
| Sentence Transformers | Text embedding model |
| PostgreSQL 16 | Database |
| pgvector | Vector storage and similarity search |
| Docker | Containerization |
| Docker Compose | PostgreSQL container management |
| Google Gemini API | AI answer generation |
| PyPDF | PDF text extraction |
| python-docx | Word document processing |
| python-pptx | PowerPoint processing |
| openpyxl | Excel processing |

### Why Hugging Face?

The project uses the open-source embedding model:

`sentence-transformers/all-MiniLM-L6-v2`

This model runs locally on the computer using CPU.

It converts document text into numerical vectors called embeddings without requiring a paid Hugging Face API.

### Why PostgreSQL and pgvector?

PostgreSQL stores document embeddings and metadata.

The pgvector extension enables vector similarity searches to retrieve document chunks relevant to a user's question.

### Why Docker Compose?

Docker Compose makes it easy to run PostgreSQL with pgvector without installing PostgreSQL directly on the computer.

### Why Google Gemini?

Google Gemini generates natural-language answers using the relevant document content retrieved by the RAG system.

The Gemini API has model-specific usage limits. Check the current pricing and free-tier availability before using it.

---

## 3. Application Architecture

This project follows a Retrieval-Augmented Generation (RAG) architecture.

### Architecture Diagram

```mermaid
flowchart TD
    A["User"] --> B["Streamlit Frontend"]
    B --> C["FastAPI Backend"]

    subgraph Document_Processing["Document Processing Pipeline"]
        C --> D["Document Upload"]
        D --> E["Text Extraction"]
        E --> F["Text Chunking"]
        F --> G["Hugging Face Embeddings"]
        G --> H[("PostgreSQL + pgvector")]
    end

    subgraph Question_Answering["Question Answering Pipeline"]
        B --> I["User Question"]
        I --> C
        C --> J["Generate Question Embedding"]
        J --> K["Similarity Search"]
        K --> H
        H --> L["Retrieve Relevant Chunks"]
        L --> M["Google Gemini API"]
        M --> N["Generated Answer"]
        N --> B
    end

    B --> O["Answer + Source Information"]
```

### How Does the Architecture Work?

#### Step 1 – Document Upload

The user uploads a document through the Streamlit frontend.

#### Step 2 – Backend Processing

Streamlit sends the uploaded document to the FastAPI backend.

#### Step 3 – Text Extraction

The backend extracts readable text from the uploaded document using the appropriate Python library.

#### Step 4 – Text Chunking

LangChain divides the extracted text into smaller chunks.

Current configuration:

- Chunk size: 1000 characters
- Chunk overlap: 200 characters

Chunking makes it easier to search smaller sections of large documents.

#### Step 5 – Embedding Generation

Hugging Face converts each text chunk into a numerical vector called an embedding.

The model used is:

`sentence-transformers/all-MiniLM-L6-v2`

#### Step 6 – Vector Storage

The generated embeddings and document metadata are stored in PostgreSQL using pgvector.

#### Step 7 – User Question

The user enters a question in the chatbot.

#### Step 8 – Similarity Search

The application converts the question into an embedding and searches for similar document embeddings.

The application retrieves the top three relevant document chunks.

#### Step 9 – Answer Generation

The retrieved document content and user question are sent to the Google Gemini API.

Gemini generates an answer based on the retrieved context.

#### Step 10 – Display Answer

The application displays the generated answer and available source information in the Streamlit interface.

---

## 4. Project Folder Structure

```text
enterprise-rag-chatbot/
│
├── app/
│   ├── main.py
│   ├── rag.py
│   └── database.py
│
├── documents/
│   └── Uploaded documents are stored here
│
├── venv/
│   └── Python virtual environment
│
├── frontend.py
│
├── requirements.txt
│
├── docker-compose.yml
│
├── .env
│
├── .gitignore
│
├── test_gemini.py
│
└── README.md
```

### Important Files

| File | Description |
|---|---|
| `frontend.py` | Streamlit chatbot interface |
| `app/main.py` | FastAPI backend and API endpoints |
| `app/rag.py` | Document extraction, chunking, retrieval, and Gemini answer generation |
| `app/database.py` | Hugging Face embeddings and PostgreSQL vector database connection |
| `docker-compose.yml` | PostgreSQL and pgvector Docker configuration |
| `requirements.txt` | Python dependencies |
| `.env` | API key and database configuration |
| `.gitignore` | Excludes sensitive and unnecessary files |
| `README.md` | Project documentation |

**Important:** The `.env`, `venv/`, and uploaded documents should not be committed to GitHub.

---

## 5. Prerequisites

Before running this project, install the following:

1. Python 3.10 or a compatible Python version.
2. Visual Studio Code (recommended).
3. Git.
4. Docker Desktop.
5. Google AI Studio API key.
6. Internet connection for downloading Python packages and the Hugging Face model.

No separate PostgreSQL installation is required because Docker Compose runs PostgreSQL inside a container.

---

## 6. Clone the Project from GitHub

Open PowerShell.

### Step 1 – Clone the repository

```powershell
git clone https://github.com/indrajam127/enterprise-rag-chatbot.git
```

### Step 2 – Navigate to the project folder

```powershell
cd enterprise-rag-chatbot
```

### Step 3 – Open the project in Visual Studio Code

```powershell
code .
```

---

## 7. Create a Python Virtual Environment

A virtual environment keeps the project's Python packages separate from other Python projects.

### Step 1 – Create the environment

```powershell
python -m venv venv
```

### Step 2 – Activate the environment

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.\venv\Scripts\Activate.ps1
```

You should see `(venv)` at the beginning of the PowerShell prompt.

### Step 3 – Upgrade pip

```powershell
python -m pip install --upgrade pip
```

---

## 8. Install Project Dependencies

All Python dependencies are listed in `requirements.txt`.

Run:

```powershell
pip install -r requirements.txt
```

To verify the installed packages:

```powershell
pip list
```

---

## 9. Configure Docker Desktop

Docker Compose is used to run PostgreSQL 16 with the pgvector extension.

### Step 1 – Download Docker Desktop

Download Docker Desktop from:

https://www.docker.com/products/docker-desktop/

Install Docker Desktop and start it.

### Step 2 – Verify Docker installation

Open PowerShell:

```powershell
docker --version
```

Verify Docker Compose:

```powershell
docker compose version
```

Both commands should return version information.

---

## 10. Configure PostgreSQL with Docker Compose

The application uses PostgreSQL 16 with pgvector.

### Docker Compose Configuration

The project uses the following `docker-compose.yml`:

```yaml
services:
  db:
    image: pgvector/pgvector:pg16
    container_name: rag-postgres
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
      POSTGRES_DB: ragdb
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d ragdb"]
      interval: 5s
      timeout: 5s
      retries: 10

volumes:
  postgres_data:
```

### Understanding the Configuration

| Configuration | Description |
|---|---|
| `pgvector/pgvector:pg16` | PostgreSQL 16 image with pgvector |
| `rag-postgres` | Docker container name |
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `POSTGRES_DB` | Database name |
| `5432:5432` | Exposes PostgreSQL port |
| `postgres_data` | Persistent database volume |
| `healthcheck` | Checks whether PostgreSQL is ready |

### Step 1 – Start PostgreSQL

Navigate to the project directory:

```powershell
cd C:\Users\ADMIN\enterprise-rag-chatbot
```

Start the database container:

```powershell
docker compose up -d
```

This command downloads the PostgreSQL image if necessary and starts the database in the background.

### Step 2 – Check the container

```powershell
docker ps
```

You should see:

```text
rag-postgres
```

### Step 3 – Check database health

```powershell
docker inspect --format='{{.State.Health.Status}}' rag-postgres
```

Expected output:

```text
healthy
```

### Step 4 – Connect to PostgreSQL

```powershell
docker exec -it rag-postgres psql -U postgres -d ragdb
```

### Step 5 – Verify pgvector

Execute this SQL command:

```sql
SELECT * FROM pg_extension WHERE extname = 'vector';
```

If pgvector is enabled, PostgreSQL will return extension information.

To exit PostgreSQL:

```sql
\q
```

### Useful Docker Commands

Check running containers:

```powershell
docker ps
```

View all containers:

```powershell
docker ps -a
```

View PostgreSQL logs:

```powershell
docker logs rag-postgres
```

Follow live logs:

```powershell
docker logs -f rag-postgres
```

Stop the database:

```powershell
docker compose stop
```

Start the stopped database:

```powershell
docker compose start
```

Stop and remove the container without deleting the database volume:

```powershell
docker compose down
```

Start the database again:

```powershell
docker compose up -d
```

**Important:** The `postgres_data` volume stores database information persistently. Avoid using `docker compose down -v`, because it deletes the volume and its stored database data.

---

## 11. Configure Environment Variables

The application requires the following environment variables:

- `GEMINI_API_KEY`
- `DATABASE_URL`

### Step 1 – Create the `.env` file

From the project root, run:

```powershell
New-Item -Path .env -ItemType File
```

If the file already exists, do not create another one.

### Step 2 – Open the file

```powershell
notepad .env
```

### Step 3 – Add the configuration

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY

DATABASE_URL=postgresql+psycopg://postgres:password@localhost:5432/ragdb
```

Replace the Gemini API key with your own key.

The database connection string points to the PostgreSQL container running locally.

Save and close the file.

**Security:** Never commit `.env` to GitHub or share your API key publicly.

---

## 12. Configure Google Gemini API

Google Gemini is used for AI-powered answer generation.

### Step 1 – Open Google AI Studio

https://aistudio.google.com/

### Step 2 – Create an API key

Create an API key for your Google AI Studio project.

### Step 3 – Add the API key to `.env`

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
```

### Step 4 – Configure the Gemini model

The current model configuration in `app/rag.py` is:

```python
MODEL_NAME = "gemini-3.5-flash-lite"
```

You can change the model by updating `MODEL_NAME`, provided the selected model is available to your API project and supports the API call used in the application.

Check the official Gemini documentation for current model names, pricing, and rate limits:

https://ai.google.dev/gemini-api/docs

---

## 13. Run the Application

The application contains two main components:

1. FastAPI backend.
2. Streamlit frontend.

Both must run simultaneously.

### Terminal 1 – Start FastAPI Backend

Open the first PowerShell terminal.

Navigate to the project:

```powershell
cd C:\Users\ADMIN\enterprise-rag-chatbot
```

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Start FastAPI:

```powershell
uvicorn app.main:app --reload
```

The backend will normally run at:

http://127.0.0.1:8000

### Verify FastAPI

Open the following URL:

http://127.0.0.1:8000

### Open Swagger API Documentation

http://127.0.0.1:8000/docs

Swagger allows you to view and test the backend API endpoints.

### Terminal 2 – Start Streamlit Frontend

Open a second PowerShell terminal.

Navigate to the project:

```powershell
cd C:\Users\ADMIN\enterprise-rag-chatbot
```

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Start Streamlit:

```powershell
streamlit run frontend.py
```

The frontend will normally run at:

http://localhost:8501

You can now upload documents and ask questions.

**Important:** Keep both terminals running while using the chatbot.

---

## 14. API Endpoints

FastAPI provides the following endpoints.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Check backend status |
| POST | `/upload` | Upload and process a document |
| POST | `/ask` | Ask a question |
| GET | `/documents` | List uploaded PDF files |
| DELETE | `/documents/{filename}` | Delete an uploaded PDF and its vector records |

### Example: Ask a Question

Endpoint:

```text
POST http://127.0.0.1:8000/ask
```

Example request:

```json
{
  "question": "What is this document about?"
}
```

The response includes the generated answer and available source information.

### Test APIs Using Swagger

Open:

http://127.0.0.1:8000/docs

1. Select an endpoint.
2. Click **Try it out**.
3. Enter the required information.
4. Click **Execute**.
5. Review the response.

---

## 15. Supported Document Formats

| Document Type | Extension | Processing Library |
|---|---|---|
| PDF | `.pdf` | PyPDF |
| Word | `.docx` | python-docx |
| Text | `.txt` | Python |
| Markdown | `.md` | Python |
| CSV | `.csv` | Python csv |
| Excel | `.xlsx` | openpyxl |
| PowerPoint | `.pptx` | python-pptx |

The application extracts readable text from these supported formats before generating embeddings.

Note: Scanned PDFs containing only images may require OCR processing, which is not currently implemented.

---

## 16. Troubleshooting

### Problem 1 – Python command not found

Check Python installation:

```powershell
python --version
```

Install Python and configure PATH if necessary.

### Problem 2 – Virtual environment activation error

Run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then:

```powershell
.\venv\Scripts\Activate.ps1
```

### Problem 3 – Missing Python packages

Run:

```powershell
pip install -r requirements.txt
```

### Problem 4 – Docker container is not running

Check:

```powershell
docker ps -a
```

Start the database:

```powershell
docker compose up -d
```

Check logs:

```powershell
docker logs rag-postgres
```

### Problem 5 – Database connection error

Check:

- Docker Desktop is running.
- The PostgreSQL container is healthy.
- Port 5432 is available.
- The `DATABASE_URL` in `.env` is correct.
- pgvector is enabled.

### Problem 6 – Gemini API error

Check:

- API key is correct.
- Selected model is available.
- API quota is available.
- Internet connection is working.

### Problem 7 – Frontend cannot connect to backend

Make sure FastAPI is running at:

```text
http://127.0.0.1:8000
```

Check `frontend.py`:

```python
API_URL = "http://127.0.0.1:8000"
```

### Problem 8 – Port already in use

Start FastAPI on another port:

```powershell
uvicorn app.main:app --reload --port 8001
```

If you change the backend port, update `API_URL` in `frontend.py` accordingly.

---

## 17. Security Notes

- Never commit `.env` to GitHub.
- Never expose API keys or database passwords.
- Do not upload confidential company documents to a public repository.
- The current upload and delete API endpoints do not implement authentication.
- Add authentication and authorization before exposing document-management endpoints publicly.
- The example Docker database credentials are for local development only.
- Do not expose PostgreSQL directly to the public internet.

---

## 18. Current Project Limitations

The current implementation is a working local prototype.

Some limitations include:

- Authentication and user-specific document access are not implemented.
- Document listing and deletion endpoints currently support PDF files only.
- OCR for scanned PDFs is not implemented.
- The application retrieves the top three matching document chunks.
- Production deployment requires additional security and configuration.

---

## 19. Future Improvements

Potential improvements include:

- Public cloud deployment.
- User login and authentication.
- Role-based document access.
- OCR support for scanned documents.
- Improved document management.
- Better retrieval and ranking.
- Chat history storage.
- Multiple-user support.
- Monitoring and logging.
- Production-grade security.

---

## 20. Git Commands – Update the Repository

After making changes to your project, use these commands from the project directory.

### Check modified files

```powershell
git status
```

### Add README and Docker Compose files

```powershell
git add README.md docker-compose.yml
```

### Add the updated requirements file if changed

```powershell
git add requirements.txt
```

### Commit changes

```powershell
git commit -m "Update project documentation and Docker setup"
```

### Push changes to GitHub

```powershell
git push origin main
```

Open your GitHub repository and refresh the page to see the updated README.

---

## 21. Project Summary

This project demonstrates how Retrieval-Augmented Generation can be used to build an AI-powered document question-answering application.

It combines:

- Document extraction.
- Text chunking.
- Local embedding generation.
- PostgreSQL vector storage.
- Docker-based database management.
- Semantic similarity search.
- AI-powered answer generation.
- REST API development.
- Interactive frontend development.

The main goal is to make business information easier to search, understand, and access using natural language.

---

## Author

**Project Name:** Enterprise Document AI Assistant – RAG Chatbot

**GitHub Repository:**

https://github.com/indrajam127/enterprise-rag-chatbot

**Technologies:** Python, RAG, LangChain, Hugging Face, PostgreSQL, pgvector, Docker, Gemini, FastAPI, Streamlit.
