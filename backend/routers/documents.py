from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from routers.auth import verify_token
from typing import List
import os

# Vector store (Chroma) optional import
try:
    from langchain_community.document_loaders import TextLoader
    from langchain_community.vectorstores import Chroma
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_openai import OpenAIEmbeddings
    VECTOR_STORE_AVAILABLE = True
except Exception:
    TextLoader = None
    Chroma = None
    RecursiveCharacterTextSplitter = None
    OpenAIEmbeddings = None
    VECTOR_STORE_AVAILABLE = False

router = APIRouter()

BASE_DOCS_DIR = os.path.join(os.path.dirname(__file__), "..", "storage", "docs")
CHROMA_DIR = os.path.join(os.path.dirname(__file__), "..", "storage", "chroma")
os.makedirs(BASE_DOCS_DIR, exist_ok=True)
os.makedirs(CHROMA_DIR, exist_ok=True)

def _connection_docs_dir(connection_id: str) -> str:
    path = os.path.join(BASE_DOCS_DIR, connection_id)
    os.makedirs(path, exist_ok=True)
    return path

def _connection_chroma_dir(connection_id: str) -> str:
    path = os.path.join(CHROMA_DIR, connection_id)
    os.makedirs(path, exist_ok=True)
    return path

@router.post("/{connection_id}/upload")
async def upload_documents(
    connection_id: str,
    username: str = Depends(verify_token),
    files: List[UploadFile] = File(...)
):
    """Upload table definitions or documentation files for a connection.
    Supported: .txt, .md, .csv, .json, .sql
    """
    saved_files = []
    docs_dir = _connection_docs_dir(connection_id)

    for f in files:
        dest_path = os.path.join(docs_dir, f.filename)
        content = await f.read()
        with open(dest_path, "wb") as out:
            out.write(content)
        saved_files.append(dest_path)

    # Ingest into Chroma vector store if available
    if VECTOR_STORE_AVAILABLE and Chroma and OpenAIEmbeddings and RecursiveCharacterTextSplitter:
        splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
        texts = []
        metadatas = []
        for path in saved_files:
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as rf:
                    data = rf.read()
                for chunk in splitter.split_text(data):
                    texts.append(chunk)
                    metadatas.append({"source": os.path.basename(path)})
            except Exception:
                continue
        if texts:
            vs = Chroma.from_texts(
                texts=texts,
                embedding=OpenAIEmbeddings(),
                metadatas=metadatas,
                persist_directory=_connection_chroma_dir(connection_id)
            )
            vs.persist()

    return {"message": "Uploaded successfully", "files": [os.path.basename(p) for p in saved_files]}

@router.get("/{connection_id}")
async def list_documents(
    connection_id: str,
    username: str = Depends(verify_token)
):
    docs_dir = _connection_docs_dir(connection_id)
    files = os.listdir(docs_dir) if os.path.exists(docs_dir) else []
    return {"files": files}

@router.delete("/{connection_id}/{filename}")
async def delete_document(
    connection_id: str,
    filename: str,
    username: str = Depends(verify_token)
):
    path = os.path.join(_connection_docs_dir(connection_id), filename)
    if os.path.exists(path):
        os.remove(path)
        return {"message": "Deleted"}
    raise HTTPException(status_code=404, detail="File not found")


