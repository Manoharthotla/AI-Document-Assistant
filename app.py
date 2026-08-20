import streamlit as st

from file_reader import read_file
from text_chunker import split_text
from embedding_store import EmbeddingStore
from answer_generator import generate_answer


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Document Assistant",
    page_icon="📚",
    layout="wide"
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "documents_processed" not in st.session_state:
    st.session_state.documents_processed = False


# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.title("📚 AI Document Assistant")

st.write(
    "Upload documents and ask questions based only "
    "on their content."
)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.header("📁 Documents")

    uploaded_files = st.file_uploader(
        "Upload files",
        type=[
            "pdf",
            "docx",
            "txt",
            "xlsx",
            "xls",
            "csv",
            "pptx"
        ],
        accept_multiple_files=True
    )

    st.divider()

    if st.button(
        "🧹 Clear Chat",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()


# --------------------------------------------------
# EMBEDDING MODEL
# --------------------------------------------------

@st.cache_resource
def load_embedding_model():

    return EmbeddingStore()


# --------------------------------------------------
# PROCESS DOCUMENTS
# --------------------------------------------------

if uploaded_files:

    embedding_store = load_embedding_model()

    all_chunks = []

    processed_files = []

    for file in uploaded_files:

        try:

            content = read_file(file)

            if content and content.strip():

                chunks = split_text(content)

                all_chunks.extend(chunks)

                processed_files.append(
                    file.name
                )

            else:

                st.warning(
                    f"⚠️ No text extracted from "
                    f"{file.name}"
                )

        except Exception as e:

            st.error(
                f"❌ Error reading {file.name}: {e}"
            )

    # ----------------------------------------------
    # Create embeddings
    # ----------------------------------------------

    if all_chunks:

        embedding_store.create_embeddings(
            all_chunks
        )

        st.session_state.documents_processed = True

        st.success(
            f"✅ {len(processed_files)} document(s) "
            f"processed successfully."
        )

        with st.expander(
            "📄 View uploaded documents"
        ):

            for filename in processed_files:

                st.write(
                    f"• {filename}"
                )

        st.caption(
            f"🔎 {len(all_chunks)} searchable "
            f"document chunks created."
        )


# --------------------------------------------------
# CHAT HISTORY
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )


# --------------------------------------------------
# QUESTION INPUT
# --------------------------------------------------

if uploaded_files and st.session_state.documents_processed:

    question = st.chat_input(
        "Ask a question about your documents..."
    )

    if question:

        # ------------------------------------------
        # Display user question
        # ------------------------------------------

        st.session_state.messages.append(
            {
                "role": "user",
                "content": question
            }
        )

        with st.chat_message("user"):

            st.markdown(question)

        # ------------------------------------------
        # Retrieve relevant chunks
        # ------------------------------------------

        with st.spinner(
            "🔎 Searching your documents..."
        ):

            results = embedding_store.search(
                question,
                top_k=6
            )

        # ------------------------------------------
        # Generate answer
        # ------------------------------------------

        with st.spinner(
            "🤖 Generating answer..."
        ):

            answer = generate_answer(
                question,
                results
            )

        # ------------------------------------------
        # Display answer
        # ------------------------------------------

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer
            }
        )

        with st.chat_message("assistant"):

            st.markdown(answer)

            # --------------------------------------
            # Source information
            # --------------------------------------

            if results:

                with st.expander(
                    "📖 View relevant document content"
                ):

                    for i, result in enumerate(
                        results,
                        1
                    ):

                        st.markdown(
                            f"**Source {i}**"
                        )

                        st.write(result)

                        if i < len(results):

                            st.divider()


# --------------------------------------------------
# INITIAL MESSAGE
# --------------------------------------------------

else:

    st.info(
        "👈 Upload one or more documents from "
        "the sidebar to start asking questions."
    )