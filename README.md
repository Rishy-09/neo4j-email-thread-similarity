# Neo4j Email Thread Similarity

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Neo4j](https://img.shields.io/badge/Neo4j-5-4581C3?logo=neo4j&logoColor=white)
![Sentence Transformers](https://img.shields.io/badge/Sentence%20Transformers-all--MiniLM--L6--v2-yellow)
![Vector Search](https://img.shields.io/badge/Vector%20Search-384D-8A2BE2)
![License](https://img.shields.io/github/license/Rishy-09/neo4j-email-thread-similarity)
![Last Commit](https://img.shields.io/github/last-commit/Rishy-09/neo4j-email-thread-similarity)

Semantic email retrieval using Sentence Transformers, Neo4j relationship embeddings, and native vector search.

The project generates a synthetic email network, embeds message content with `all-MiniLM-L6-v2`, stores emails as relationships in Neo4j, and retrieves semantically similar messages using cosine similarity.

> **Data notice:** All people and emails included in this repository are synthetic. No personal email data is included.

[Technical Report](docs/technical-report.md)

---

## Overview

Traditional email search relies heavily on exact words.

This project explores a different approach:

```text
Synthetic People + Emails
           |
           v
Sentence Transformer
all-MiniLM-L6-v2
           |
           v
384-D Email Embeddings
           |
           v
Neo4j Graph
Person -[EMAILED]-> Person
           |
           v
Relationship Vector Index
           |
           v
Semantic Similarity Search
```

Instead of storing an email as an isolated document, the graph preserves both its semantic representation and its communication context.

---

## Key Features

- Synthetic email-network generator
- 25 synthetic people
- 100 synthetic emails
- Sentence Transformer embeddings
- `all-MiniLM-L6-v2` embedding model
- 384-dimensional dense vectors
- Emails modeled as Neo4j `EMAILED` relationships
- Native Neo4j relationship vector index
- Cosine-similarity retrieval
- Sender/receiver-filtered semantic search
- Reproducible JSON datasets
- Cypher queries for indexing and retrieval
- Docker-compatible local Neo4j setup

---

## Tech Stack

| Layer            | Technology            |
| ---------------- | --------------------- |
| Language         | Python                |
| Graph Database   | Neo4j 5               |
| Embeddings       | Sentence Transformers |
| Model            | `all-MiniLM-L6-v2`    |
| Vector Dimension | 384                   |
| Similarity       | Cosine                |
| Graph Access     | Neo4j Python Driver   |
| Runtime          | Local / Docker        |

---

## Graph Model

People are represented as graph nodes:

```text
(:Person)
```

Emails are represented as relationships:

```text
(:Person)-[:EMAILED]->(:Person)
```

Each `EMAILED` relationship contains email metadata together with its semantic embedding.

Conceptually:

```text
Alice
  |
  | EMAILED
  | subject
  | body
  | intent_type
  | thread_id
  | timestamp
  | embedding[384]
  v
Bob
```

This makes the communication topology and semantic representation queryable within the same database.

---

## Vector Search

The project creates a native Neo4j vector index directly on email relationships:

```cypher
CREATE VECTOR INDEX emailed_embedding_idx IF NOT EXISTS
FOR ()-[r:EMAILED]-() ON (r.embedding)
OPTIONS { indexConfig: {
  `vector.dimensions`: 384,
  `vector.similarity_function`: 'cosine'
}};
```

A seed email can then be used to retrieve semantically similar relationships:

```cypher
CALL db.index.vector.queryRelationships(
  'emailed_embedding_idx',
  10,
  seed.embedding
)
YIELD relationship AS rel, score
```

The repository also contains a filtered variant that combines vector similarity with sender and receiver constraints.

---

## Project Structure

```text
neo4j-email-thread-similarity/
|
+-- cypher/
|   +-- create_indexes.cypher
|   +-- similarity_search.cypher
|   +-- filtered_similarity_search.cypher
|
+-- data/
|   +-- fake_people.json
|   +-- fake_emails.json
|
+-- docs/
|   +-- images/
|   +-- Step0.pdf
|   +-- technical-report.md
|
+-- src/
|   +-- generate_fake_emails.py
|   +-- load_data_to_neo4j.py
|
+-- .env.example
+-- .gitignore
+-- requirements.txt
+-- README.md
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- Docker Desktop or a Neo4j 5 instance

### Install Dependencies

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Then:

```bash
pip install -r requirements.txt
```

---

## Run Neo4j with Docker

Example:

```bash
docker run \
  --name neo4j-email-sim \
  --publish 7474:7474 \
  --publish 7687:7687 \
  --env NEO4J_AUTH=neo4j/YOUR_SECURE_PASSWORD \
  --detach \
  neo4j:5
```

Neo4j Browser will then be available at:

```text
http://localhost:7474
```

---

## Configure Connection

Set the following environment variables:

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=YOUR_SECURE_PASSWORD
```

Never commit real credentials.

---

## Generate Synthetic Data

```bash
python src/generate_fake_emails.py
```

This creates:

```text
data/fake_people.json
data/fake_emails.json
```

The default generator produces:

| Dataset              | Count |
| -------------------- | ----: |
| People               |    25 |
| Emails               |   100 |
| Embedding dimensions |   384 |

Email bodies are embedded using:

```text
sentence-transformers/all-MiniLM-L6-v2
```

---

## Load the Graph

```bash
python src/load_data_to_neo4j.py
```

The loader:

1. reads the synthetic JSON datasets;
2. connects to Neo4j;
3. creates `Person` nodes;
4. creates `EMAILED` relationships;
5. stores email embeddings on those relationships;
6. verifies resulting graph counts.

---

## Create Indexes

Run:

```text
cypher/create_indexes.cypher
```

This creates:

- the 384-dimensional relationship vector index;
- an index on `sender_id`;
- an index on `receiver_id`.

---

## Similarity Queries

### General semantic similarity

```text
cypher/similarity_search.cypher
```

Given an email ID, the query retrieves the most semantically similar emails based on their embeddings.

### Sender/receiver-filtered similarity

```text
cypher/filtered_similarity_search.cypher
```

This first retrieves vector candidates and then constrains the results to a specified sender and receiver.

---

## Why Relationship Embeddings?

Many vector-search examples represent documents as nodes.

Here, an email naturally describes an interaction:

```text
sender -> email -> receiver
```

Representing the email as an `EMAILED` relationship keeps the message attached directly to its communication context.

The relationship can simultaneously carry:

- semantic embedding
- sender
- receiver
- subject
- message body
- intent
- thread information
- timestamp

This allows graph constraints and semantic similarity to be combined in the same query.

---

## Privacy & Security

- All repository data is synthetic.
- No real email inboxes are included.
- Neo4j credentials should be supplied through environment variables.
- `.env` and local virtual environments are excluded from Git.
- Real email datasets should never be committed to a public repository without appropriate sanitization.

---

## Limitations

- The dataset is synthetic and intentionally small.
- `all-MiniLM-L6-v2` embeds message text but does not explicitly model entire conversation histories.
- Sender/receiver filtering is applied after vector candidate retrieval.
- No benchmark against alternative embedding models is included yet.
- The project currently focuses on retrieval rather than clustering or classification.

---

## Roadmap

- [ ] Add automated tests
- [ ] Add thread-level embeddings
- [ ] Compare multiple embedding models
- [ ] Add hybrid graph + semantic ranking
- [ ] Add similarity-score evaluation
- [ ] Add a small CLI
- [ ] Add visualization examples
- [ ] Test against a larger sanitized dataset

---

## Documentation

For the original implementation walkthrough, setup notes, query design, and project results:

**[Read the Technical Report](docs/technical-report.md)**

---

## Author

**Naman Chanana**

Built as an exploration of semantic retrieval over communication graphs using sentence embeddings and Neo4j vector search.
