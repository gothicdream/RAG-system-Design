<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&amp;color=0:0D1117,50:164E63,100:2563EB&amp;height=220&amp;section=header&amp;text=Graph-Augmented%20RAG&amp;fontSize=42&amp;fontColor=FFFFFF&amp;fontAlignY=39&amp;desc=System%20Design%20%7C%20Technical%20Q%26A&amp;descSize=18&amp;descAlignY=60" width="100%" alt="Graph-Augmented RAG — System Design and Technical Q&A" />

<h3>Retrieve evidence. Connect concepts. Generate grounded answers.</h3>

<p>A research-oriented retrieval-augmented generation project for technical questions and distributed systems.</p>

<a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-0D1117?style=for-the-badge&amp;logo=python&amp;logoColor=FFD43B" alt="Python" /></a>
<a href="https://jupyter.org/"><img src="https://img.shields.io/badge/Jupyter-0D1117?style=for-the-badge&amp;logo=jupyter&amp;logoColor=F37626" alt="Jupyter" /></a>
<a href="https://qdrant.tech/"><img src="https://img.shields.io/badge/Qdrant-0D1117?style=for-the-badge&amp;logoColor=white" alt="Qdrant" /></a>
<a href="https://docs.ragas.io/"><img src="https://img.shields.io/badge/RAGAS-0D1117?style=for-the-badge&amp;logoColor=white" alt="RAGAS" /></a>

<br />

<a href="https://github.com/gothicdream/RAG-system-Design/stargazers"><img src="https://img.shields.io/github/stars/gothicdream/RAG-system-Design?style=flat-square&amp;color=38BDF8" alt="Stars" /></a>
<a href="https://github.com/gothicdream/RAG-system-Design/network/members"><img src="https://img.shields.io/github/forks/gothicdream/RAG-system-Design?style=flat-square&amp;color=38BDF8" alt="Forks" /></a>
<a href="https://github.com/gothicdream/RAG-system-Design/commits/main/"><img src="https://img.shields.io/github/last-commit/gothicdream/RAG-system-Design?style=flat-square&amp;color=22C55E" alt="Last commit" /></a>

<br />
<br />

<a href="#objective">Objective</a> · <a href="#system-architecture">Architecture</a> · <a href="#getting-started">Setup</a> · <a href="#evaluation">Evaluation</a> · <a href="#repository-structure">Project structure</a>

</div>

---

## Objective

A conventional language model may produce plausible answers without evidence from the technical material a developer actually wants to consult. System design questions also frequently involve relationships between concepts: replication, consistency, availability, partitioning and failure recovery.

This project explores a graph-augmented RAG approach to technical question answering. Its goal is to combine document retrieval with structured concept relationships, and evaluate answer quality using a repeatable workflow rather than relying on intuition alone.

<table>
<tr>
<td width="50%" valign="top">
<h3>01 / The problem</h3>
<ul><li>Technical knowledge is distributed across documents.</li><li>Questions often require related concepts, not isolated passages.</li><li>Fluent answers are not necessarily grounded answers.</li></ul>
</td>
<td width="50%" valign="top">
<h3>02 / The approach</h3>
<ul><li>Prepare documents as searchable chunks.</li><li>Explore vector retrieval and knowledge graph context.</li><li>Measure retrieval and response quality with evaluation.</li></ul>
</td>
</tr>
</table>

## System architecture

The following diagram is a **conceptual system design**. Consult the notebook and source for the precise retrieval algorithm, graph integration and model configuration.

```mermaid
flowchart TD
    subgraph OFF[01 · Knowledge preparation]
      D[Technical documents] --> I[Document ingestion]
      I --> C[Processed chunks]
      C --> V[Vector index / Qdrant]
      C --> G[Knowledge graph]
    end
    subgraph ON[02 · Question answering]
      Q[User question] --> R[Retrieve relevant context]
      V --> R
      G -. Related concepts .-> R
      R --> P[Context assembly]
      Q --> P
      P --> L[Language model]
      L --> A[Generated answer]
    end
    subgraph EV[03 · Quality evaluation]
      A --> E[RAGAS evaluation]
      R --> E
      E --> S[Evaluation scorecard]
    end
    classDef input fill:#1E3A8A,stroke:#60A5FA,color:#FFFFFF;
    classDef engine fill:#164E63,stroke:#22D3EE,color:#FFFFFF;
    classDef graph fill:#4C1D95,stroke:#A78BFA,color:#FFFFFF;
    classDef output fill:#14532D,stroke:#4ADE80,color:#FFFFFF;
    class D,Q input;
    class I,C,V,R,P,L engine;
    class G graph;
    class A,E,S output;
```

### Engineering components

| Component | Responsibility | Project reference |
|:--|:--|:--|
| Document ingestion | Load and prepare source material | [`ingestion/loaders.py`](ingestion/loaders.py) |
| Processed corpus | Store reusable text chunks | [`Data/processed_chunks.json`](Data/processed_chunks.json) |
| Vector store | Persist local Qdrant index data | `qdrant_db/` (local) |
| Knowledge graph | Serialized graph artifact | `Data/knowledge_graph.pkl` (local) |
| Experimentation | Notebook-based project workflow | [`Test.ipynb`](Test.ipynb) |
| Evaluation | Inspect evaluation implementation and outputs | [`Evals/`](Evals/) |
| Scorecard | Recorded RAGAS evaluation results | [`Data/ragas_evaluation_scorecard.csv`](Data/ragas_evaluation_scorecard.csv) |

## Technology stack

| Technology | Purpose |
|:--|:--|
| [Python](https://www.python.org/) | Data processing and RAG implementation |
| [Jupyter](https://jupyter.org/) | Interactive experiments and workflow execution |
| [Qdrant](https://qdrant.tech/) | Vector storage and semantic retrieval |
| [RAGAS](https://docs.ragas.io/) | RAG quality evaluation |
| Knowledge graph | Representation of relationships among concepts |

Model names, embedding dimensions and package versions should be taken from the implementation and dependency configuration, not inferred from the architecture.

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/gothicdream/RAG-system-Design.git
cd RAG-system-Design
```

### 2. Create a virtual environment

<details open>
<summary><b>Windows / PowerShell</b></summary>

```powershell
python -m venv .senv
.\.senv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

If PowerShell blocks activation, use `.\.senv\Scripts\python.exe` to run Python directly.

</details>

<details>
<summary><b>Linux / macOS</b></summary>

```bash
python3 -m venv .senv
source .senv/bin/activate
python -m pip install --upgrade pip
```

</details>

### 3. Install dependencies

If a `requirements.txt` file is provided in the repository:

```bash
python -m pip install -r requirements.txt
```

Otherwise, follow the dependency manifest if present, or review installation cells and imports in `Test.ipynb`, `ingestion/` and `Evals/`. Use a Python version compatible with those dependencies.

Install JupyterLab and the kernel package if they are not already installed:

```bash
python -m pip install jupyterlab ipykernel
```

### 4. Configure the environment

Review the notebook configuration for the required models, credentials, collection settings and source data paths. Set provider credentials locally using the exact variable names expected by the code. Never commit API keys or private data.

> [!IMPORTANT]
> `qdrant_db/` and `Data/knowledge_graph.pkl` may be excluded from version control. A fresh clone may require running the document preparation, indexing and graph-building cells before attempting a query. Only load trusted pickle artifacts.

### 5. Run the notebook

```bash
python -m jupyterlab
```

Open [`Test.ipynb`](Test.ipynb), select the Python environment created above, review the setup cells and execute the workflow in dependency order. If the kernel is missing, register it with `python -m ipykernel install --user --name rag-system --display-name "Python (RAG system)"`.

### Example questions

These are suggested test prompts, not recorded outputs.

| Area | Question |
|:--|:--|
| Distributed systems | How do synchronous and asynchronous replication differ? |
| Availability | What happens to a distributed system during a network partition? |
| Scalability | When should a system use sharding rather than replication? |
| Reliability | How can a service prevent cascading failures? |
| AI systems | What does a knowledge graph add to vector-based retrieval? |

## Evaluation

<div align="center">
<a href="Data/ragas_evaluation_scorecard.csv"><img src="https://img.shields.io/badge/VIEW-EVALUATION%20SCORECARD-16A34A?style=for-the-badge&amp;labelColor=0D1117" alt="View evaluation scorecard" /></a>
<a href="Evals/"><img src="https://img.shields.io/badge/EXPLORE-EVALUATION%20CODE-2563EB?style=for-the-badge&amp;labelColor=0D1117" alt="Explore evaluation code" /></a>
</div>

A RAG system should be assessed on the evidence it retrieves as well as the answer it generates. The table below describes common RAGAS evaluation dimensions; the actual metrics and scores are defined by the evaluation implementation and CSV.

| Metric | Interpretation |
|:--|:--|
| Faithfulness | Are answer claims supported by retrieved evidence? |
| Answer relevancy | Does the answer address the question? |
| Context precision | Are relevant passages prioritized? |
| Context recall | Does retrieved evidence cover the expected answer? |

To reproduce results, use the dataset, metric definitions and model configuration in `Evals/`. For a fair comparison between vector-only and graph-augmented retrieval, keep the evaluation dataset and judge settings fixed. No benchmark values are asserted here; see the recorded scorecard.

## Repository structure

Known project paths, including local generated artifacts:

```text
RAG-system-Design/
├── Data/
│   ├── processed_chunks.json
│   ├── ragas_evaluation_scorecard.csv
│   └── knowledge_graph.pkl           # local generated artifact
├── Evals/                            # evaluation workflow
├── ingestion/
│   └── loaders.py                    # ingestion logic
├── qdrant_db/                        # local vector index
├── Test.ipynb                        # experiment notebook
├── .gitignore
└── README.md
```

## Design trade-offs

| Decision | Benefit | Trade-off |
|:--|:--|:--|
| Document chunking | Focused searchable text units | Smaller chunks can lose context |
| Vector search | Semantic similarity | Similarity is not proof of relevance |
| Graph context | Explicit concept relationships | Graph construction and maintenance cost |
| RAG evaluation | Repeatable quality comparisons | Depends on dataset and evaluator quality |

## Roadmap

Suggested next engineering improvements:

- [ ] Pin dependencies and document exact model configuration.
- [ ] Document how to regenerate graph and vector indexes from a sample corpus.
- [ ] Benchmark vector-only versus graph-augmented retrieval.
- [ ] Track retrieval latency alongside answer quality.
- [ ] Add automated smoke tests and a reproducible entry point.

## Contributing

Suggestions, bug reports and technical discussions are welcome through [GitHub Issues](https://github.com/gothicdream/RAG-system-Design/issues). For proposed changes, open a focused pull request with a description of the implementation and testing performed.

---

<div align="center">
<h3>gothicdream / AI Engineering</h3>
<p>Retrieval-Augmented Generation · Knowledge Graphs · System Design</p>
<a href="https://github.com/gothicdream">GitHub profile</a> · <a href="https://github.com/gothicdream/RAG-system-Design">Project</a> · <a href="https://github.com/gothicdream/RAG-system-Design/issues">Issues</a>
<p>If this project helps you understand RAG systems, consider leaving a star.</p>
<img src="https://capsule-render.vercel.app/api?type=waving&amp;color=0:2563EB,100:0D1117&amp;height=90&amp;section=footer" width="100%" alt="" />
</div>
