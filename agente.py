import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_cohere import CohereEmbeddings, ChatCohere
from langchain_classic.chains import RetrievalQA

# 1. Cargar la API key desde el archivo .env
load_dotenv()

CARPETA = "documentos"

def cargar_documentos():
    """Lee todos los PDF y CSV de la carpeta 'documentos' y los junta en una sola lista."""
    documentos = []

    for archivo in os.listdir(CARPETA):
        ruta = os.path.join(CARPETA, archivo)

        if archivo.endswith(".pdf"):
            loader = PyPDFLoader(ruta)
            documentos.extend(loader.load())

        elif archivo.endswith(".csv"):
            loader = CSVLoader(ruta, encoding="utf-8")
            documentos.extend(loader.load())

    print(f"Se cargaron {len(documentos)} fragmentos de documentos en total.")
    return documentos


def crear_base_vectorial(documentos):
    """Parte los documentos en pedazos pequeños y crea la base de datos vectorial (FAISS)."""

    # Partimos el texto en pedazos de ~500 caracteres, con 50 de solape entre ellos
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    fragmentos = splitter.split_documents(documentos)
    print(f"Se generaron {len(fragmentos)} fragmentos pequeños para indexar.")

    # Creamos los embeddings usando Cohere
    embeddings = CohereEmbeddings(model="embed-multilingual-v3.0")

    # Guardamos todo en una base vectorial local (FAISS)
    base_vectorial = FAISS.from_documents(fragmentos, embeddings)
    return base_vectorial


def crear_agente(base_vectorial):
    """Crea la cadena que conecta la búsqueda de documentos con el modelo de lenguaje."""

    modelo = ChatCohere(model="command-a-03-2025", temperature=0)

    agente = RetrievalQA.from_chain_type(
        llm=modelo,
        retriever=base_vectorial.as_retriever(search_kwargs={"k": 4}),
        return_source_documents=True,
    )
    return agente


def main():
    print("Cargando documentos...")
    documentos = cargar_documentos()

    print("Creando base de datos vectorial (esto puede tardar un momento)...")
    base_vectorial = crear_base_vectorial(documentos)

    print("Construyendo el agente...")
    agente = crear_agente(base_vectorial)

    print("\n¡Listo! Escribe tu pregunta sobre AuraFlow (o 'salir' para terminar)\n")

    while True:
        pregunta = input("Tu pregunta: ")
        if pregunta.lower() in ["salir", "exit", "quit"]:
            print("¡Hasta luego!")
            break

        respuesta = agente.invoke({"query": pregunta})
        print("\n🤖 Respuesta:", respuesta["result"])
        print("\n(Fuentes usadas para responder:)")
        for doc in respuesta["source_documents"]:
            origen = doc.metadata.get("source", "desconocido")
            print("  -", origen)
        print()


if __name__ == "__main__":
    main()
    