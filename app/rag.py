
import os
import csv
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors

from pypdf import PdfReader
from docx import Document as WordDocument
from pptx import Presentation
from openpyxl import load_workbook

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.database import vector_store


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

load_dotenv()

MODEL_NAME = "gemini-3.5-flash-lite"

SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt",
    ".md",
    ".csv",
    ".xlsx",
    ".pptx",
}

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = None


# --------------------------------------------------
# INITIALIZE GEMINI
# --------------------------------------------------

def load_chat_model():
    global client

    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing from your .env file."
        )

    if client is None:
        print("Connecting to Google Gemini...")

        client = genai.Client(
            api_key=GEMINI_API_KEY
        )

        print("Gemini connected successfully!")


# --------------------------------------------------
# GENERATE ANSWER USING GEMINI
# --------------------------------------------------

def generate_answer(question, context):

    load_chat_model()

    prompt = f"""
You are an enterprise document assistant.

Your task is to answer questions using only the
information provided in the uploaded document context.

Rules:
1. Use only the supplied document context.
2. Do not invent or assume information.
3. If the answer is not available in the context,
   clearly say that the information is not available
   in the uploaded documents.
4. Give clear, accurate and helpful answers.
5. Use simple language.

DOCUMENT CONTEXT:

{context}

USER QUESTION:

{question}

Provide your answer:
"""

    max_attempts = 4

    for attempt in range(max_attempts):

        try:
            print(
                f"Generating answer using Gemini "
                f"(attempt {attempt + 1})..."
            )

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            if response.text:
                return response.text.strip()

            return "Gemini returned an empty response. Please try again."

        except errors.APIError as e:

            status_code = getattr(e, "code", None)

            if status_code not in (500, 502, 503, 504):
                raise

            if attempt < max_attempts - 1:

                wait_time = 5 * (2 ** attempt)

                print(
                    f"Gemini temporarily unavailable. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

            else:
                raise RuntimeError(
                    "Gemini is currently unavailable after "
                    "multiple attempts. Please try again later."
                ) from e


# --------------------------------------------------
# EXTRACT TEXT FROM DIFFERENT DOCUMENT FORMATS
# --------------------------------------------------

def extract_document(file_path, filename):

    extension = Path(filename).suffix.lower()

    extracted_data = []

    # PDF
    if extension == ".pdf":

        reader = PdfReader(file_path)

        for page_number, page in enumerate(
            reader.pages,
            start=1
        ):

            text = page.extract_text() or ""

            if text.strip():
                extracted_data.append(
                    (text, page_number)
                )

    # WORD
    elif extension == ".docx":

        document = WordDocument(file_path)

        content = []

        for paragraph in document.paragraphs:

            if paragraph.text.strip():
                content.append(paragraph.text)

        for table in document.tables:

            for row in table.rows:

                row_text = " | ".join(
                    cell.text for cell in row.cells
                )

                if row_text.strip():
                    content.append(row_text)

        if content:
            extracted_data.append(
                ("\n".join(content), 1)
            )

    # TEXT AND MARKDOWN
    elif extension in [".txt", ".md"]:

        text = Path(file_path).read_text(
            encoding="utf-8",
            errors="replace"
        )

        if text.strip():
            extracted_data.append((text, 1))

    # CSV
    elif extension == ".csv":

        content = []

        with open(
            file_path,
            "r",
            encoding="utf-8-sig",
            errors="replace",
            newline=""
        ) as csv_file:

            reader = csv.reader(csv_file)

            for row in reader:

                row_text = " | ".join(row)

                if row_text.strip():
                    content.append(row_text)

        if content:
            extracted_data.append(
                ("\n".join(content), 1)
            )

    # EXCEL
    elif extension == ".xlsx":

        workbook = load_workbook(
            file_path,
            read_only=True,
            data_only=True
        )

        for sheet in workbook.worksheets:

            content = []

            for row in sheet.iter_rows(
                values_only=True
            ):

                row_text = " | ".join(
                    str(value) if value is not None else ""
                    for value in row
                )

                if row_text.strip():
                    content.append(row_text)

            if content:
                extracted_data.append(
                    ("\n".join(content), sheet.title)
                )

        workbook.close()

    # POWERPOINT
    elif extension == ".pptx":

        presentation = Presentation(file_path)

        for slide_number, slide in enumerate(
            presentation.slides,
            start=1
        ):

            content = []

            for shape in slide.shapes:

                if shape.has_text_frame:

                    if shape.text.strip():
                        content.append(shape.text)

                if shape.has_table:

                    for row in shape.table.rows:

                        row_text = " | ".join(
                            cell.text for cell in row.cells
                        )

                        if row_text.strip():
                            content.append(row_text)

            if content:
                extracted_data.append(
                    ("\n".join(content), slide_number)
                )

    else:
        raise ValueError(
            f"Unsupported document format: {extension}"
        )

    if not extracted_data:
        raise ValueError(
            "No readable text found in this document."
        )

    return extracted_data


# --------------------------------------------------
# INGEST DOCUMENT INTO VECTOR DATABASE
# --------------------------------------------------

def ingest_document(file_path, filename):

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    extracted_data = extract_document(
        file_path,
        filename
    )

    documents = []

    for text, page_number in extracted_data:

        documents.append(
            Document(
                page_content=text,
                metadata={
                    "source": filename,
                    "page": str(page_number)
                }
            )
        )

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = text_splitter.split_documents(
        documents
    )

    if not chunks:
        raise ValueError(
            "No readable text chunks were created."
        )

    vector_store.add_documents(chunks)

    return len(chunks)


# --------------------------------------------------
# ASK QUESTION USING RAG
# --------------------------------------------------

def ask_question(question):

    # Search relevant document chunks
    results = vector_store.similarity_search_with_score(
        question,
        k=3
    )

    if not results:
        return (
            "I could not find relevant information "
            "in the uploaded documents.",
            []
        )

    context_parts = []
    sources = []

    for document, score in results:

        source = document.metadata.get(
            "source",
            "Unknown"
        )

        page = document.metadata.get(
            "page",
            "Unknown"
        )

        context_parts.append(
            f"Source: {source}\n"
            f"Page/Location: {page}\n"
            f"Content:\n{document.page_content}"
        )

        source_info = {
            "document": source,
            "page": page
        }

        if source_info not in sources:
            sources.append(source_info)

    context = "\n\n".join(context_parts)
    context = context[:4000]

    # Generate answer using Gemini
    answer = generate_answer(
        question,
        context
    )

    return answer, sources
