# TalentMatchAI

Internal chatbot prototype for IT companies to ask questions about programmers, teams, and projects. This project leverages **GraphRAG** (Graph Retrieval-Augmented Generation) using Neo4j and LangChain to provide more accurate and structured answers than traditional Naive RAG systems.

## 🚀 Overview

TalentMatchAI is designed to help recruitment and project management teams find the best talent for their projects. It ingests CVs (programmers), Project descriptions, and RFPs (Request for Proposals) into a Neo4j Knowledge Graph. Users can then interact with this data via a Streamlit-based chat interface.

### Key Features
- **Data Generation**: Automatically generate realistic programmer profiles, CVs (PDF), projects, and RFPs.
- **Knowledge Graph Ingestion**: Extract entities and relationships from unstructured PDFs and JSON files using LLM-based graph transformers.
- **Hybrid RAG**: Uses Neo4j for structured querying (Cypher) and metadata-rich retrieval.
- **Streamlit Frontend**: User-friendly chat interface with multi-conversation support.
- **RAG Evaluation**: A dedicated module to compare GraphRAG performance against Naive RAG using ground truth answers.

## 🛠️ Stack

- **Language**: Python 3.13+
- **Package Manager**: [uv](https://github.com/astral-sh/uv)
- **Frameworks**: 
  - [LangChain](https://github.com/langchain-ai/langchain) (Orchestration, Graph Transformers)
  - [Streamlit](https://streamlit.io/) (Frontend)
  - [Neo4j](https://neo4j.com/) (Graph Database)
  - [ChromaDB](https://www.trychroma.com/) (Vector Store for Naive RAG comparison)
- **LLM**: Azure OpenAI (GPT-5 mini, GPT-4.1)
- **Infrastructure**: Docker Compose (for Neo4j)

## 📋 Requirements

- **Python**: 3.13 or higher.
- **Docker**: For running Neo4j.
- **Azure OpenAI API Key**: Required for data generation, ingestion, and chat.
- **Environment Variables**: See [Environment Variables](#-environment-variables) section.

## ⚙️ Setup & Run

### 1. Clone and Install Dependencies
```powershell
# Using uv (recommended)
uv sync
```

### 2. Configure Environment
Create a `.env` file in the root directory:
```env
OPENAI_API_KEY=your_azure_openai_api_key
AZURE_OPENAI_API_KEY=your_azure_openai_api_key
NEO4J_URL=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password123
# Add other Azure-specific variables if required by your deployment
```

### 3. Start Neo4j
```powershell
docker-compose up -d
```

### 4. Generate & Ingest Data
Before running the app, you need to populate the database.
```powershell
# 1. Generate realistic data (CVs, Projects, RFPs)
uv run python data_ingestion\generate_data.py

# 2. Ingest CVs into Knowledge Graph
uv run python data_ingestion\ingest_cvs.py

# 3. Ingest Projects into Knowledge Graph
uv run python data_ingestion\ingest_projects.py

# 4. Ingest RFPs into Knowledge Graph
uv run python data_ingestion\ingest_rfps.py
```

### 5. Run the Application
```powershell
uv run streamlit run streamlit_frontend.py
```

## 📜 Scripts

- `data_ingestion\generate_data.py`: Generates mock data based on `configs\config.toml`.
- `data_ingestion\ingest_cvs.py`: Processes PDF CVs and builds the Neo4j graph.
- `data_ingestion\ingest_projects.py`: Ingests project JSON data.
- `data_ingestion\ingest_rfps.py`: Ingests RFP PDF data.
- `rag_evaluation\compare_systems.py`: Runs a comparison between GraphRAG and Naive RAG.
- `rag_evaluation\generate_ground_truth.py`: Generates ground truth for evaluation.

## 🧪 Tests & Evaluation

The project includes an evaluation module to measure RAG performance.

1.  **Generate Ground Truth**:
    ```powershell
    uv run python rag_evaluation\generate_ground_truth.py
    ```
2.  **Run Comparison**:
    ```powershell
    uv run python rag_evaluation\compare_systems.py
    ```
    Results will be stored in `rag_evaluation\results\comparison_table.md`.

## 📁 Project Structure

```text
TalentMatchAI/
├── chat_agent/            # LLM agents and Cypher query logic
├── configs/               # Configuration files (TOML)
├── data/                  # Generated PDFs and JSON data
├── data_ingestion/        # Scripts for data generation and Neo4j ingestion
├── rag_evaluation/        # RAG performance comparison tools
├── streamlit_frontend.py  # Main entry point for the UI
├── docker-compose.yml     # Neo4j infrastructure
├── pyproject.toml         # Dependencies and project metadata
└── uv.lock                # Locked dependency versions
```

## 🔐 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | Azure OpenAI API Key | - |
| `AZURE_OPENAI_API_KEY` | Duplicate of above for some modules | - |
| `NEO4J_URL` | Neo4j Connection URL | `bolt://localhost:7687` |
| `NEO4J_USER` | Neo4j Username | `neo4j` |
| `NEO4J_PASSWORD` | Neo4j Password | `password123` |

