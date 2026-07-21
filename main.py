import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_cohere import CohereEmbeddings, ChatCohere
from langchain_classic.chains import RetrievalQA

load_dotenv()

CARPETA = "documentos"

app = FastAPI(title="Agente AuraFlow")

# Permitimos que cualquier página web pueda llamar a esta API (útil para pruebas y demos)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Variable global donde guardaremos el agente ya construido
agente_global = None


class Pregunta(BaseModel):
    pregunta: str


def cargar_documentos():
    documentos = []
    for archivo in os.listdir(CARPETA):
        ruta = os.path.join(CARPETA, archivo)
        if archivo.endswith(".pdf"):
            documentos.extend(PyPDFLoader(ruta).load())
        elif archivo.endswith(".csv"):
            documentos.extend(CSVLoader(ruta, encoding="utf-8").load())
    return documentos


def construir_agente():
    documentos = cargar_documentos()
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    fragmentos = splitter.split_documents(documentos)

    embeddings = CohereEmbeddings(model="embed-multilingual-v3.0")
    base_vectorial = FAISS.from_documents(fragmentos, embeddings)

    modelo = ChatCohere(model="command-a-03-2025", temperature=0)

    return RetrievalQA.from_chain_type(
        llm=modelo,
        retriever=base_vectorial.as_retriever(search_kwargs={"k": 4}),
        return_source_documents=True,
    )


@app.on_event("startup")
def cargar_agente_al_iniciar():
    """Esto corre UNA sola vez, cuando el servidor arranca (no en cada pregunta)."""
    global agente_global
    print("Cargando documentos y construyendo el agente, espera un momento...")
    agente_global = construir_agente()
    print("¡Agente listo para recibir preguntas!")


@app.get("/")
def inicio():
    return {"mensaje": "El agente de AuraFlow está funcionando. Usa POST /preguntar para hacer consultas."}


@app.post("/preguntar")
def preguntar(datos: Pregunta):
    respuesta = agente_global.invoke({"query": datos.pregunta})

    fuentes = []
    for doc in respuesta["source_documents"]:
        origen = doc.metadata.get("source", "desconocido")
        if origen not in fuentes:
            fuentes.append(origen)

    return {
        "pregunta": datos.pregunta,
        "respuesta": respuesta["result"],
        "fuentes": fuentes,
    }
