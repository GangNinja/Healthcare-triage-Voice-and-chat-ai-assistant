import os
import chromadb
from typing import Optional
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_groq import ChatGroq
from config.settings import GROQ_API_KEY, GROQ_MODEL, CHROMA_DB_PATH

os.makedirs(CHROMA_DB_PATH, exist_ok=True)
os.makedirs("./data/knowledge_base", exist_ok=True)
os.makedirs("./data/sales_scripts", exist_ok=True)


def load_knowledge_base() -> Optional[Chroma]:
    """
    Load all documents from data/ folders into ChromaDB vector store.
    This is what trains the AI on your personal data.
    """
    from langchain_community.embeddings import HuggingFaceEmbeddings

    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    # Load existing DB if it exists
    if os.path.exists(os.path.join(CHROMA_DB_PATH, "chroma.sqlite3")):
        vectorstore = Chroma(
            persist_directory=CHROMA_DB_PATH,
            embedding_function=embeddings,
        )
        return vectorstore

    # Otherwise build from scratch
    documents = []

    # Load about_me.txt
    about_me_path = "./data/about_me.txt"
    if os.path.exists(about_me_path):
        loader = TextLoader(about_me_path, encoding="utf-8")
        documents.extend(loader.load())

    # Load sales scripts
    scripts_path = "./data/sales_scripts"
    if os.listdir(scripts_path):
        loader = DirectoryLoader(scripts_path, glob="**/*.txt", loader_cls=TextLoader)
        documents.extend(loader.load())

    # Load knowledge base
    kb_path = "./data/knowledge_base"
    if os.listdir(kb_path):
        loader = DirectoryLoader(kb_path, glob="**/*.txt", loader_cls=TextLoader)
        documents.extend(loader.load())

    if not documents:
        print("⚠️  No documents found. Add content to data/ folders to train the AI.")
        return None

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(documents)

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DB_PATH,
    )
    vectorstore.persist()
    print(f"✅ Knowledge base built with {len(chunks)} chunks.")
    return vectorstore


def query_knowledge_base(question: str, vectorstore: Optional[Chroma] = None) -> str:
    """
    Query the knowledge base for relevant info using simple RAG pattern.
    Used by AI agents during calls.
    """
    if vectorstore is None:
        vectorstore = load_knowledge_base()

    if vectorstore is None:
        return "No knowledge base available."

    # Get relevant documents
    docs = vectorstore.similarity_search(question, k=3)
    if not docs:
        return "No relevant information found in the knowledge base."

    # Build context from retrieved documents
    context = "\n\n".join([doc.page_content for doc in docs])

    # Call LLM with context
    api_key_value = GROQ_API_KEY.get_secret_value() if GROQ_API_KEY is not None else None
    try:
        from pydantic import SecretStr
        api_key_for_chatgroq = SecretStr(api_key_value) if api_key_value is not None else None
    except Exception:
        api_key_for_chatgroq = None

    llm = ChatGroq(api_key=api_key_for_chatgroq, model=GROQ_MODEL, temperature=0.2)
    
    prompt = f"""Based on the following context, please answer the question.

Context:
{context}

Question: {question}

Answer:"""

    try:
        response = llm.invoke(prompt)
        return response.content if hasattr(response, 'content') else str(response)
    except Exception as e:
        print(f"⚠️ LLM query failed: {e}")
        return f"Based on our knowledge base: {context[:500]}..."


def refresh_knowledge_base():
    """
    Clear and rebuild the knowledge base.
    Call this after adding new documents.
    """
    import shutil
    import time
    
    if os.path.exists(CHROMA_DB_PATH):
        # Retry logic for Windows file locking issues
        max_retries = 3
        for attempt in range(max_retries):
            try:
                shutil.rmtree(CHROMA_DB_PATH)
                break
            except PermissionError as e:
                if attempt < max_retries - 1:
                    print(f"⚠️ Permission denied, retrying in 1s... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(1)
                else:
                    print(f"⚠️ Could not fully clear ChromaDB: {e}")
                    print("   Some files may be locked. Consider restarting the server.")
                    # Continue anyway - load_knowledge_base will work with existing DB
    os.makedirs(CHROMA_DB_PATH, exist_ok=True)
    return load_knowledge_base()