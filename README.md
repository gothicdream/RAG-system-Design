<a name="readme-top"></a>

<div align="center">
  <h1><img src="docs/readme/graph-header.svg" width="100%" alt="Graph-Augmented RAG — Technical Q&amp;A for distributed systems" /></h1>
  <p>
    <a href="https://www.python.org/"><img alt="Python" src="https://img.shields.io/badge/Python-101D35?style=for-the-badge&amp;logo=python&amp;logoColor=FFD56A" /></a>
    <a href="https://jupyter.org/"><img alt="Jupyter" src="https://img.shields.io/badge/Jupyter-101D35?style=for-the-badge&amp;logo=jupyter&amp;logoColor=FF9567" /></a>
    <a href="https://qdrant.tech/"><img alt="Qdrant" src="https://img.shields.io/badge/Qdrant-101D35?style=for-the-badge&amp;logo=qdrant&amp;logoColor=FF7398" /></a>
    <a href="https://docs.ragas.io/"><img alt="RAGAS" src="https://img.shields.io/badge/RAGAS-101D35?style=for-the-badge" /></a>
  </p>
  <p><strong>Can a knowledge graph help a language model explain a stale read?</strong></p>
  <p>
    <a href="Test.ipynb"><strong>Open notebook</strong></a> &nbsp;·&nbsp;
    <a href="#quickstart">Quickstart</a> &nbsp;·&nbsp;
    <a href="#architecture">Architecture</a> &nbsp;·&nbsp;
    <a href="#evaluation">Evaluation</a> &nbsp;·&nbsp;
    <a href="Data/ragas_evaluation_scorecard.csv"><strong>View scorecard</strong></a>
  </p>
</div>

## Why did the old name come back?

> I changed my display name from Sam to Sammy. The app said “Saved.” Why did I see Sam again when I refreshed?

**Graph-Augmented RAG** is a notebook experiment in retrieval-augmented generation for system design questions. It explores how vector search and a knowledge graph can bring together evidence from different documents.

Consider this example. The app writes to a primary database and reads from a replica.

| Event | Primary | Read replica |
| --- | :---: | :---: |
| Before the edit | `Sam` | `Sam` |
| The primary confirms the write | `Sammy` | `Sam` |
| The refresh reads from the replica | `Sammy` | **`Sam`** |
| The replica catches up | `Sammy` | `Sammy` |

**Why the answer needs two pieces of evidence**

1. **Write acknowledgement.** With asynchronous replication, the primary can confirm the save before the replica applies it.
2. **Read routing.** If the refresh reaches that replica during the delay, the app can still display `Sam`.

Try the question in [the notebook](Test.ipynb). Does Qdrant retrieve evidence for both steps? If it finds only the first, which linked concept could lead to the second?

## Architecture

In this conceptual design, the dashed line shows where related concepts could add context to vector search. See [the notebook](Test.ipynb) for the retrieval logic and model settings.

```mermaid
flowchart LR
    D["Text chunks"] --> V["Qdrant"]
    D --> G["Concept graph"]
    V --> C["Retrieved context"]
    G -.-> C
    Q["Question"] --> V
    Q --> A["LLM answer"]
    C --> A
    C --> E["RAGAS"]
    A --> E

    classDef input fill:#132744,stroke:#7EA6DC,color:#F0F6FF
    classDef search fill:#0B3A41,stroke:#50E3CA,color:#D9FFF6
    classDef concepts fill:#332852,stroke:#B6A0FF,color:#F4EFFF
    classDef result fill:#15375F,stroke:#69C4FF,color:#E4F6FF
    class D,Q input
    class V,C search
    class G concepts
    class A,E result
```

<details>
<summary><strong>Project files and local indexes</strong></summary>

| Path | What to look for |
| --- | --- |
| [`Test.ipynb`](Test.ipynb) | Setup, model configuration and experiments |
| [`ingestion/loaders.py`](ingestion/loaders.py) | How source documents are loaded |
| [`Data/processed_chunks.json`](Data/processed_chunks.json) | Text units available for indexing |
| `qdrant_db/` | Local Qdrant vector index |
| `Data/knowledge_graph.pkl` | Local graph of concept relationships |
| [`Evals/`](Evals/) | Evaluation code and metric settings |
| [`Data/ragas_evaluation_scorecard.csv`](Data/ragas_evaluation_scorecard.csv) | Recorded evaluation results |

</details>

## Quickstart

Use a Python version compatible with the notebook dependencies. Choose your platform below.

### 1. Clone and set up Python

<details open>
<summary><strong>Windows · PowerShell</strong></summary>

```powershell
git clone https://github.com/gothicdream/RAG-system-Design.git
Set-Location -Path RAG-system-Design
python -m venv .senv
.\.senv\Scripts\Activate.ps1
python -m pip install --upgrade pip
if (Test-Path -LiteralPath .\requirements.txt) { python -m pip install -r requirements.txt }
python -m pip install jupyterlab ipykernel
```

If script activation is blocked, skip the activation line and use `.\.senv\Scripts\python.exe` in place of `python` for the remaining commands.

</details>

<details>
<summary><strong>macOS · Linux</strong></summary>

```bash
git clone https://github.com/gothicdream/RAG-system-Design.git
cd RAG-system-Design
python3 -m venv .senv
source .senv/bin/activate
python -m pip install --upgrade pip
if [ -f requirements.txt ]; then python -m pip install -r requirements.txt; fi
python -m pip install jupyterlab ipykernel
```

</details>

### 2. Check the project settings

- **Packages** — If there is no `requirements.txt`, review the setup cells in [`Test.ipynb`](Test.ipynb) and the imports in [`ingestion/`](ingestion/) and [`Evals/`](Evals/). Install the required packages in the same environment.
- **Models** — Check which providers the notebook uses. Set any required credentials locally using the variable names in the code. Keep secrets out of Git and notebook outputs.
- **Data** — Check source paths, collection names and embedding settings before indexing.

### 3. Open the notebook

```bash
python -m jupyterlab Test.ipynb
```

Select the kernel for `.senv`. Run setup and data preparation first, then build any missing indexes before running the query cells. Try the [display-name question](#why-did-the-old-name-come-back) and inspect the retrieved passages alongside the answer.

> [!IMPORTANT]
> A fresh clone may lack `qdrant_db/` and `Data/knowledge_graph.pkl`. Rebuild missing artifacts from trusted data. Only load pickle files from sources you trust.

<details>
<summary><strong>Jupyter does not list the environment</strong></summary>

Run this command from the activated environment, then select **Python (Graph RAG)** in Jupyter.

```bash
python -m ipykernel install --user --name graph-rag --display-name "Python (Graph RAG)"
```

</details>

## Evaluation

[**Open the RAGAS scorecard**](Data/ragas_evaluation_scorecard.csv) &nbsp;·&nbsp; [Inspect the evaluation code](Evals/)

Use the scorecard for recorded values and the evaluation code for the exact metrics. These four common checks show how to review the display-name example.

| Check | What to ask |
| --- | --- |
| **Context precision** | Do passages about replica lag rank above generic database introductions? |
| **Context recall** | Does the evidence cover both write acknowledgement and read routing? |
| **Faithfulness** | Does the answer treat replica lag as a possibility when the evidence leaves other causes open? |
| **Answer relevancy** | Does the answer explain how a successful save and an old value can coexist? |

### A comparison to run

Run the same questions with **vector search alone** and **vector search plus graph context**. Keep the corpus, context budget, generator and evaluator settings fixed. Compare answers side by side and record retrieval latency. For each changed answer, identify the passage that made the difference.

<details>
<summary><strong>Four more questions to try</strong></summary>

| Topic | Prompt |
| --- | --- |
| Replication | How does waiting for a replica to acknowledge a write affect latency? |
| Availability | What can a client still do when two database regions lose contact? |
| Scaling | Would adding read replicas fix a workload dominated by writes? |
| Resilience | How could retries turn a slow dependency into a cascading failure? |

</details>

<details>
<summary><strong>Design trade-offs</strong></summary>

| Choice | Benefit | What to watch |
| --- | --- | --- |
| Smaller chunks | Focused matches | A condition may be separated from the claim it qualifies. |
| Vector search | Finds passages with similar meaning | Similar wording can hide a different failure mode. |
| Graph expansion | Surfaces connected concepts | Extra hops can add irrelevant text and increase latency. |
| Automated evaluation | Makes repeated comparisons easier | Scores depend on the test set and evaluator configuration. |

</details>

## Roadmap

- [ ] Pin dependencies and document the model and embedding settings.
- [ ] Add a small corpus and a repeatable way to rebuild both indexes.
- [ ] Compare retrieval quality and latency with graph context on and off.
- [ ] Add a smoke test that runs one question from retrieval through evaluation.

## Contributing

Found a question the system gets wrong? [Open an issue](https://github.com/gothicdream/RAG-system-Design/issues) with the question, the relevant passages and the answer you expected. Remove credentials and private data before sharing.

For a pull request, describe the change, how you tested it and any effect on retrieval quality or latency.

---

<div align="center">
  <p>
    <a href="https://github.com/gothicdream"><strong>@gothicdream</strong></a> &nbsp;·&nbsp;
    <a href="https://github.com/gothicdream/RAG-system-Design">Repository</a> &nbsp;·&nbsp;
    <a href="https://github.com/gothicdream/RAG-system-Design/issues">Issues</a>
  </p>
  <p>
    <a href="https://github.com/gothicdream/RAG-system-Design/stargazers"><img src="https://img.shields.io/github/stars/gothicdream/RAG-system-Design?style=flat-square&amp;labelColor=101D35&amp;color=58E6C1" alt="GitHub stars" /></a>
    <a href="https://github.com/gothicdream/RAG-system-Design/network/members"><img src="https://img.shields.io/github/forks/gothicdream/RAG-system-Design?style=flat-square&amp;labelColor=101D35&amp;color=80C7FF" alt="GitHub forks" /></a>
    <a href="https://github.com/gothicdream/RAG-system-Design/commits/main/"><img src="https://img.shields.io/github/last-commit/gothicdream/RAG-system-Design?style=flat-square&amp;labelColor=101D35&amp;color=B6A1FF" alt="Last commit" /></a>
  </p>
  <a href="#readme-top"><img src="docs/readme/graph-footer.svg" width="100%" alt="gothicdream — Graph-Augmented RAG. Back to top" /></a>
</div>
