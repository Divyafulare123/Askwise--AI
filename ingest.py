import glob
import os

from config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    EMBEDDING_MODEL,
    PINECONE_INDEX,
)
from embeddings.sentence_transformer import SentenceEmbedding
from loaders.pdf_loader import PDFLoader
from splitters.text_splitter import TextSplitter
from vectorstores.pinecone_store import PineconeStore


def main():
    pdf_paths = sorted(glob.glob(os.path.join("data", "raw", "*.pdf")))

    if not pdf_paths:
        raise SystemExit("No PDF files found in data/raw.")

    documents = []
    pdf_loader = PDFLoader()
    text_splitter = TextSplitter(CHUNK_SIZE, CHUNK_OVERLAP)

    for pdf_path in pdf_paths:
        loaded_documents = pdf_loader.load(pdf_path)
        documents.extend(text_splitter.split(loaded_documents))

    embedding = SentenceEmbedding(EMBEDDING_MODEL).get_model()
    vectorstore = PineconeStore(PINECONE_INDEX, embedding)
    vectorstore.create_store(documents)

    print(f"Ingested {len(documents)} chunks from {len(pdf_paths)} PDF file(s).")


if __name__ == "__main__":
    main()