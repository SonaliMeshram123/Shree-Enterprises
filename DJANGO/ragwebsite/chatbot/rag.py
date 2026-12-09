from pathlib import Path
from bs4 import BeautifulSoup
from django.conf import settings
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


# Website HTML files folder
TEMPLATE_DIR = (
    Path(settings.BASE_DIR)
    / "chatbot"
    / "templates"
    / "chatbot"
)

# FAISS index save folder
INDEX_DIR = Path(settings.BASE_DIR) / "chatbot" / "faiss_index"

HTML_FILES = {
    "Home Page": "home.html",
    "About Page": "about.html",
    "Training Page": "training.html",
    "Contact Page": "contact.html",
}

# Free, locally running embedding model
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

_embeddings = None
_vectorstore = None


def get_embeddings():
    global _embeddings

    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )

    return _embeddings


def read_website_pages():
    documents = []

    for page_name, file_name in HTML_FILES.items():
        file_path = TEMPLATE_DIR / file_name

        if not file_path.exists():
            print(f"WARNING: File not found: {file_path}")
            continue

        html_content = file_path.read_text(encoding="utf-8")
        soup = BeautifulSoup(html_content, "html.parser")

        # CSS, JavaScript aur non-visible fallback content remove karo
        for element in soup(["script", "style", "noscript"]):
            element.decompose()

        page_text = soup.get_text(separator=" ", strip=True)

        if page_text:
            documents.append(
                Document(
                    page_content=f"{page_name}\n{page_text}",
                    metadata={"source": file_name, "page": page_name},
                )
            )

    if not documents:
        raise ValueError(
            f"No website content found. Check HTML files in: {TEMPLATE_DIR}"
        )

    return documents


def build_vectorstore():
    # 1. Read HTML pages
    documents = read_website_pages()
    print(f"Pages read: {len(documents)}")

    # 2. Split pages into smaller chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
    )

    chunks = splitter.split_documents(documents)
    print(f"Chunks created: {len(chunks)}")

    # 3. Create embeddings and FAISS index
    vectorstore = FAISS.from_documents(
        documents=chunks,
        embedding=get_embeddings(),
    )

    # 4. Save index on disk
    vectorstore.save_local(str(INDEX_DIR))

    print(f"FAISS index saved at: {INDEX_DIR}")
    return vectorstore


def get_vectorstore():
    global _vectorstore

    if _vectorstore is None:
        index_file = INDEX_DIR / "index.faiss"
        metadata_file = INDEX_DIR / "index.pkl"

        if not index_file.exists() or not metadata_file.exists():
            raise FileNotFoundError(
                "RAG index not found. Run build_vectorstore() first."
            )

        # Only load an index you created and trust yourself.
        _vectorstore = FAISS.load_local(
            str(INDEX_DIR),
            get_embeddings(),
            allow_dangerous_deserialization=True,
        )

    return _vectorstore


def get_relevant_context(question, k=3):
    vectorstore = get_vectorstore()

    # Search for the most relevant chunks
    results = vectorstore.similarity_search(question, k=k)

    if not results:
        return ""

    context_parts = []

    for doc in results:
        source = doc.metadata.get("source", "Website")
        context_parts.append(
            f"Source: {source}\n{doc.page_content}"
        )

    return "\n\n".join(context_parts)