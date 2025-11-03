# RCA-Log-Analysis-AI-Agent
Automated Root Cause Analysis using Vector Embeddings &amp; Knowledge Base Search

An intelligent **Root Cause Analysis (RCA)** assistant that analyzes system and service logs to identify likely error sources and suggest debugging actions.
This project leverages **vector embeddings** and **semantic similarity search** to match new errors with past log incidents and known fixes.

---

## Project Overview

Traditional log analysis requires manually searching across thousands of entries to trace an error’s origin.
The **RCA Log Analysis AI Agent** automates this process by:

1. **Parsing raw logs** from multiple system components.
2. **Normalizing and structuring** them into a uniform format.
3. **Creating semantic embeddings** for logs and knowledge-base (KB) fixes using a Hugging Face model.
4. **Retrieving the most relevant logs and KB suggestions** based on the user’s error description.
5. Displaying results and recommendations through a simple **Streamlit** interface.

---

##  Project Structure

```
TECHM/
│
├── data/
│   ├── events.jsonl           # Normalized log data
│   ├── events.index           # Log embedding index
│   ├── events_map.json        # Mapping for events
│   ├── kb.json                # Knowledge base of known fixes
│   ├── kb.index               # KB embedding index
│   └── kb_map.json            # Mapping for KB entries
│
├── logs/                      # Contains generated or system logs
│
├── src/
│   ├── normalize_logs.py      # Parses and structures raw logs
│   ├── embed_and_retrieve.py  # Embeds logs & KB, builds similarity index
│   ├── build_kb.py            # Builds knowledge base JSON
│   └── __pycache__/           # Cached files
│
├── app.py                     # Streamlit UI for querying the agent
├── generate_logs.py           # Simulates log data generation
├── requirements.txt           # Dependencies
└── venv/                      # Virtual environment (not included in repo)
```

---

##  How It Works

1. **Log Generation**

   * The `generate_logs.py` script creates mock logs for components such as `system`, `notifier`, and `data_structure`.

2. **Normalization**

   * `normalize_logs.py` extracts timestamps, error codes, and messages from raw log files
     → output stored in `data/events.jsonl`.

3. **Embedding & Indexing**

   * `embed_and_retrieve.py` converts each log entry and KB fix into vector embeddings using the
     `all-MiniLM-L6-v2` model from Hugging Face.
   * These embeddings are stored in similarity indices for quick retrieval.

4. **Query & Prediction**

   * `app.py` (Streamlit app) allows users to enter an error message or code.
   * The system retrieves:

     * Top matching logs
     * Related KB fixes
     * Recommended actions based on similarity scores.

---

##  Tech Stack

* **Python** — Core language
* **Streamlit** — Frontend interface
* **Sentence Transformers (Hugging Face)** — For semantic embeddings
* **FAISS** — For similarity-based retrieval
* **Regex & JSON** — For log parsing and structuring

---

##  Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/RCA-Log-Analysis-Agent.git
cd RCA-Log-Analysis-Agent
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate   # (Windows)
# or
source venv/bin/activate   # (Mac/Linux)
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Generate Logs & Normalize Data

```bash
python generate_logs.py
python src/normalize_logs.py
```

### 5. Create Embeddings & Indexes

```bash
python src/embed_and_retrieve.py
```

### 6. Run the Streamlit App

```bash
streamlit run app.py
```

---

##  Example Query

**Input:**

```
Error Code: 404
```

**Output:**

* Displays top matching logs (system/debug/notifier).
* Suggests relevant KB entries (e.g., KB06: Fix route mapping or add missing route).
* Provides a recommended action and confidence score.

---

## 🌟 Key Features

* Multi-component log ingestion (System, Notifier, Library, etc.)
* Consistent JSONL schema for all log data
* Semantic matching of user queries with historical incidents
* Quick RCA recommendations without manual log search
* Lightweight and easily extensible for future integrations


