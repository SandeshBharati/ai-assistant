import os
from dotenv import load_dotenv
from groq import Groq
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.embeddings import OllamaEmbeddings


load_dotenv()



# GROQ CLIENT
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

CHROMA_PATH = "chroma_db"



# EMBEDDING MODEL
def get_embedding_model():

    return OllamaEmbeddings(
        model="nomic-embed-text"
    )


# LOAD VECTORSTORE
def get_vectorstore():

    return Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=get_embedding_model()
    )



# INGEST RAW TEXT
def ingest_document(text: str):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=50
    )

    chunks = splitter.split_text(text)
    vectorstore = get_vectorstore()
    vectorstore.add_texts(chunks)

    return {
        "chunks_added": len(chunks)
    }



# INGEST PDF
def ingest_pdf(pdf_path: str):
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = splitter.split_documents(documents)
    texts = []
    metadatas = []

    for chunk in chunks:
        texts.append(chunk.page_content)
        metadatas.append(chunk.metadata)
    vectorstore = get_vectorstore()
    vectorstore.add_texts(
        texts=texts,
        metadatas=metadatas
    )

    return {
        "chunks_added": len(texts)
    }



# RETRIEVE DOCUMENTS
def retrieve_docs(query: str):
    vectorstore = get_vectorstore()
    results = vectorstore.similarity_search(query,k=3)
    docs = []
    for r in results:
        docs.append({
            "content": r.page_content,
            "metadata": r.metadata
        })

    return docs


# GENERATE RAG ANSWER
def generate_rag_answer(query: str):
    docs = retrieve_docs(query) 
    # safeguard
    if not docs:

        return {
            "answer": "No relevant documents found.",
            "sources": []
        }

    context = "\n\n".join([doc["content"] for doc in docs])

    prompt = f"""
You are an internal IT assistant.

Answer ONLY from the provided context.

If the answer is not available,
say:
"I don't have enough information."

Context:
{context}

Question:
{query}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    answer = response.choices[0].message.content

    return {
        "answer": answer,
        "sources": docs
    }