# 🤖 Agente de IA — AuraFlow

Agente de inteligencia artificial capaz de responder preguntas en lenguaje natural sobre la documentación de **AuraFlow**, una plataforma SaaS de automatización de flujos de trabajo mediante agentes de IA.

El sistema lee automáticamente documentos PDF y CSV (guía de usuario, FAQ, política de privacidad, términos de uso y planes/precios), construye una base de conocimiento a partir de ellos, y responde preguntas citando siempre la fuente de la que obtuvo la información.

**🔗 Aplicación en vivo:** https://auraflow-agente.onrender.com/docs

---

## 📸 Evidencia del deploy funcionando

![Deploy funcionando en Render](capturas/deploy-funcionando.png)

> **Nota sobre el proveedor de nube:** el proyecto se desplegó en **Render** en lugar de OCI Compute. Se intentó crear la cuenta de Oracle Cloud, pero el proceso de verificación de identidad/tarjeta no se completó a tiempo (falla reportada por el propio sistema de Oracle durante el registro). Dado que la consigna especifica que las tecnologías sugeridas —incluyendo OCI— "no son obligaciones" y que "el proyecto es de quien lo crea", se optó por Render como alternativa de despliegue en la nube, cumpliendo el mismo objetivo: exponer el agente públicamente en internet.

---

## 🏗️ Arquitectura

```
┌─────────────────┐     ┌──────────────────┐     ┌───────────────────┐
│   Documentos     │     │   Procesamiento   │     │   Agente RAG       │
│  (PDF / CSV)     │ --> │  PyPDF + Pandas   │ --> │  LangChain +       │
│                  │     │  + Text Splitter  │     │  Cohere (LLM +     │
└─────────────────┘     └──────────────────┘     │  Embeddings)        │
                                                     └─────────┬──────────┘
                                                               │
                                                               v
                                                     ┌───────────────────┐
                                                     │  Base vectorial     │
                                                     │  FAISS (búsqueda    │
                                                     │  por similitud)     │
                                                     └─────────┬──────────┘
                                                               │
                                                               v
                                                     ┌───────────────────┐
                                                     │   API REST          │
                                                     │   (FastAPI)         │
                                                     │   POST /preguntar   │
                                                     └─────────┬──────────┘
                                                               │
                                                               v
                                                     ┌───────────────────┐
                                                     │  Deploy en la nube  │
                                                     │  (Render)           │
                                                     │  Acceso público     │
                                                     └───────────────────┘
```

**¿Cómo funciona el agente (RAG — Retrieval-Augmented Generation)?**

1. **Carga**: se leen todos los archivos de `/documentos` (PDF con `PyPDFLoader`, CSV con `CSVLoader`).
2. **Fragmentación**: el texto se divide en fragmentos pequeños (~500 caracteres) con `RecursiveCharacterTextSplitter`, para que la búsqueda sea precisa.
3. **Embeddings**: cada fragmento se convierte en un vector numérico con el modelo `embed-multilingual-v3.0` de Cohere.
4. **Indexado**: los vectores se almacenan en una base de datos vectorial local con **FAISS**.
5. **Búsqueda + generación**: al recibir una pregunta, se buscan los 4 fragmentos más relevantes y se le pasan al modelo `command-a-03-2025` de Cohere, que redacta la respuesta final basándose únicamente en esa información (no inventa datos fuera de los documentos).
6. **API**: todo se expone a través de un endpoint REST construido con **FastAPI**.

---

## 🛠️ Tecnologías usadas

| Categoría | Tecnología |
|---|---|
| Lenguaje | Python 3.14 |
| Framework del agente | LangChain (`langchain`, `langchain-classic`, `langchain-cohere`) |
| Lectura de documentos | PyPDF, Pandas |
| Modelo de lenguaje / Embeddings | Cohere (`command-a-03-2025` + `embed-multilingual-v3.0`) |
| Base vectorial | FAISS |
| API web | FastAPI + Uvicorn |
| Despliegue | Render (Web Service, plan Free) |
| Control de versiones | Git + GitHub |

---

## 💬 Ejemplos de preguntas y respuestas

| Pregunta | Respuesta del agente |
|---|---|
| ¿Cuánto cuesta el plan Pro y cuántas ejecuciones mensuales incluye? | El plan Pro tiene un costo de $29 USD mensuales o $290 USD anuales e incluye 2,000 ejecuciones mensuales. |
| ¿Qué incluye el plan Empresarial? | Precio mensual $99 / anual $990, agentes IA ilimitados, 10,000+ ejecuciones mensuales, soporte dedicado 24/7, acceso API avanzado, 30 días de prueba. |
| ¿Puedo usar código Python o JavaScript dentro de mis flujos? | Sí, AuraFlow permite la inserción de código Python o JavaScript en nodos específicos para flujos de lógica avanzada. |
| ¿Cuáles son los métodos de pago que acepta AuraFlow? | AuraFlow acepta tarjetas de crédito, débito y transferencias bancarias a través de sus procesadores seguros. |
| ¿Qué medidas de seguridad usa AuraFlow para proteger mis datos? | Implementa cifrado de datos en tránsito y en reposo, y medidas técnicas y organizativas robustas según su Política de Privacidad. |

Cada respuesta incluye además la lista de documentos fuente de donde se extrajo la información (campo `"fuentes"` en la respuesta JSON).

---

## 📁 Estructura del repositorio

```
auraflow-agente/
├── main.py                  # API web (FastAPI) — el archivo que corre en producción
├── agente.py                # Versión de consola del agente (para pruebas locales por terminal)
├── probar_lectura.py        # Script simple para verificar que los documentos se leen bien
├── requirements.txt         # Librerías necesarias del proyecto
├── .gitignore                # Excluye venv/, .env y archivos temporales
├── documentos/                # Base de conocimiento del agente
│   ├── Guia_Usuario_AuraFlow.pdf
│   ├── FAQ_AuraFlow_Completo.pdf
│   ├── Politica_Privacidad_AuraFlow.pdf
│   ├── Terminos_de_Uso_AuraFlow.pdf
│   └── Planes_Precios_AuraFlow.csv
└── README.md
```

---

## ▶️ Cómo ejecutar el proyecto localmente

### 1. Clonar el repositorio
```bash
git clone https://github.com/taniaaby/auraflow-agente.git
cd auraflow-agente
```

### 2. Crear y activar un entorno virtual
```bash
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # macOS / Linux
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar la API key de Cohere
Crear un archivo `.env` en la raíz del proyecto con:
```
COHERE_API_KEY=tu_api_key_aqui
```
(Se puede obtener una key gratuita en https://dashboard.cohere.com)

### 5. Ejecutar

**Opción A — Modo consola** (preguntas y respuestas por terminal):
```bash
python agente.py
```

**Opción B — Modo API web** (recomendado):
```bash
uvicorn main:app --reload
```
Luego abrir en el navegador: `http://127.0.0.1:8000/docs` para probar el endpoint `POST /preguntar` de forma interactiva.

---

## ☁️ Despliegue en la nube

El proyecto está desplegado como **Web Service** en Render, conectado directamente a este repositorio de GitHub (despliegue automático ante cada `push` a `main`).

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Variable de entorno configurada:** `COHERE_API_KEY`

**URL pública:** https://auraflow-agente.onrender.com

> ⚠️ Al usar el plan gratuito de Render, el servicio "duerme" tras ~15 minutos de inactividad. La primera solicitud tras ese periodo puede tardar entre 30 y 60 segundos adicionales mientras el servidor despierta.

---

## 👤 Autor/a

Proyecto desarrollado por Tania Orantes— 2026.
