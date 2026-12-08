
import streamlit as st
import requests
from urllib.parse import quote

API_URL = "http://127.0.0.1:8000"

# Page configuration
st.set_page_config(
    page_title="Enterprise AI Assistant",
    page_icon="🤖",
    layout="wide"
)

# Application title
st.title("🤖 Enterprise Document AI Assistant")
st.caption("Upload company documents and ask questions using AI.")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []


# =====================================
# SIDEBAR: DOCUMENT MANAGEMENT
# =====================================

with st.sidebar:

    st.header("📄 Upload Documents")

    uploaded_file = st.file_uploader(
    "Choose a document",
    type=["pdf", "docx", "txt", "md", "csv", "xlsx", "pptx"]
)

    if st.button("Upload PDF", use_container_width=True):

        if uploaded_file is None:
            st.warning("Please select a PDF file.")

        else:
            try:
                with st.spinner("Uploading PDF..."):

                    response = requests.post(
                        f"{API_URL}/upload",
                        files={
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                "application/pdf"
                            )
                        },
                        timeout=180
                    )

                if response.ok:
                    result = response.json()

                    st.success("Document uploaded successfully!")
                    st.write("Filename:", result["filename"])
                    st.write("Chunks:", result["chunks_created"])

                    st.rerun()

                else:
                    st.error(response.text)

            except requests.RequestException as error:
                st.error(f"Upload failed: {error}")

    # Document list
    st.divider()
    st.header("📚 Uploaded Documents")

    try:
        response = requests.get(
            f"{API_URL}/documents",
            timeout=30
        )

        response.raise_for_status()

        documents = response.json().get("documents", [])

        if documents:

            for doc in documents:

                filename = doc["filename"]

                st.write(f"📄 {filename}")

                st.caption(
                    f"Size: {doc['size_kb']} KB"
                )

                if st.button(
                    "🗑️ Delete",
                    key=f"delete_{filename}",
                    use_container_width=True
                ):

                    try:
                        encoded_filename = quote(filename, safe="")

                        delete_response = requests.delete(
                            f"{API_URL}/documents/{encoded_filename}",
                            timeout=60
                        )

                        if delete_response.ok:
                            st.success("Document deleted successfully!")
                            st.rerun()

                        else:
                            st.error(delete_response.text)

                    except requests.RequestException as error:
                        st.error(f"Delete failed: {error}")

        else:
            st.info("No documents uploaded yet.")

    except requests.RequestException as error:
        st.error(f"Unable to load documents: {error}")

    # Clear chat
    st.divider()

    if st.button("🧹 Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# =====================================
# MAIN CHAT INTERFACE
# =====================================

st.subheader("💬 Chat with Your Documents")

st.write(
    "Ask questions about your uploaded company documents."
)

# Display chat history
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        sources = message.get("sources", [])

        if sources:

            with st.expander("📚 View Sources"):

                for source in sources:

                    st.write(
                        f"📄 {source['document']} "
                        f"- Page {source['page']}"
                    )


# User question input
question = st.chat_input(
    "Ask something about your company documents..."
)


# =====================================
# PROCESS USER QUESTION
# =====================================

if question:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate AI answer
    with st.chat_message("assistant"):

        try:

            with st.spinner("Searching your documents..."):

                response = requests.post(
                    f"{API_URL}/ask",
                    json={
                        "question": question
                    },
                    timeout=120
                )

                response.raise_for_status()

                result = response.json()

                answer = result.get(
                    "answer",
                    "No answer returned."
                )

                sources = result.get("sources", [])

            st.markdown(answer)

            # Display source documents
            if sources:

                with st.expander("📚 View Sources"):

                    for source in sources:

                        st.write(
                            f"📄 {source['document']} "
                            f"- Page {source['page']}"
                        )

            # Save assistant response
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": sources
            })

        except requests.RequestException as error:

            error_message = (
                f"Unable to contact the chatbot API: {error}"
            )

            st.error(error_message)

            st.session_state.messages.append({
                "role": "assistant",
                "content": error_message
            })
