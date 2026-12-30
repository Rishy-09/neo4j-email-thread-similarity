Below is a stepâ€‘byâ€‘step guide to set up Neo4j using Docker Desktop and verify connectivity. Itâ€™s designed to be straightforward even if youâ€™re new to Docker. At the end youâ€™ll find a report snippet you can copy into your Markdown file.

---

### Stepâ€‘byâ€‘step Neo4j setup with Docker

1. **Open a terminal window.**

   * On Windows, you can use **PowerShell** or **Command Prompt**.
   * On macOS or Linux, use the **Terminal** application.
   * If you prefer, Docker Desktop also provides an integrated terminal.

2. **Pull the Neo4j image (oneâ€‘time operation).**
   In the terminal, type:

   ```bash
   docker pull neo4j:5
   ```

   This downloads the Neo4j 5 image if you donâ€™t already have it.

3. **Start a Neo4j container.**
   Use the following command (all on one line) to run the container in the background with ports exposed and a default password set:

   ```bash
   docker run --name neo4j-email-sim \
     --publish=7474:7474 --publish=7687:7687 \
     --env NEO4J_AUTH=neo4j/YOUR_SECURE_PASSWORD \
     -d neo4j:5
   ```

   * `--name neo4j-email-sim` gives your container a friendly name.
   * `--publish=7474:7474` and `--publish=7687:7687` map Neo4jâ€™s HTTP and Bolt ports to your machine.
   * `--env NEO4J_AUTH=neo4j/YOUR_SECURE_PASSWORD` sets the username (`neo4j`) and the initial password; replace `YOUR_SECURE_PASSWORD` with something secure.
   * `-d` runs the container in detached (background) mode.

   *Tip:* If you want Neo4j to store data between restarts, add a volume mount: `--volume=/path/to/your/data:/data`. For this challenge, a temporary container is sufficient.

4. **Check that the container is running.**
   In the terminal, run:

   ```bash
   docker ps
   ```

   You should see a line showing `neo4j-email-sim` with `Up` status and the two port mappings. This confirms Neo4j is running.

5. **Connect via the browser.**

   * Open your web browser and navigate to `http://localhost:7474`.
   * You should see the Neo4j Browser login page.
   * Enter `neo4j` as the username and the password you specified (`YOUR_SECURE_PASSWORD`).
   * Once logged in, youâ€™ll be at the Neo4j Browser. This confirms you can connect via HTTP.

6. **Verify Bolt connectivity (optional).**
   If you plan to interact with Neo4j from Python later, you can quickly test connectivity by running this short Python script in your terminal:

![alt text](report/image2.png)

   If it prints â€œBolt connection worksâ€ without errors, the Neo4j Bolt endpoint is reachable.

7. **What to do if it doesnâ€™t work.**

   * If `docker ps` doesnâ€™t list the container, check that Docker Desktop is running and repeat the `docker run` command.
   * If the browser cannot connect, ensure no firewall or VPN is blocking portâ€¯7474.
   * If the Bolt test fails, doubleâ€‘check that you used the correct password and that `neo4j` is listed in `docker ps`.

---

### Report snippet for Stepâ€¯0 (Docker setup)

You can add the following section to your Markdown report to document how you set up Neo4j and verified connectivity:

````
### Neo4j Docker setup and connectivity check

To run Neo4j locally for this project, I used Docker. I opened a terminal and downloaded the Neo4j 5 image:

```bash
docker pull neo4j:5
````

Then I started a container named `neo4j-email-sim` in the background with the HTTP and Bolt ports exposed and an initial password:

```bash
docker run --name neo4j-email-sim \
  --publish=7474:7474 --publish=7687:7687 \
  --env NEO4J_AUTH=neo4j/<my-password> \
  -d neo4j:5
```

The `NEO4J_AUTH` variable sets the default username (`neo4j`) and password, and the `--publish` options expose ports 7474 and 7687 for HTTP and Bolt access. After running `docker ps`, the container showed as `Up`, confirming that Neo4j was running.

To confirm HTTP access, I opened `http://localhost:7474` in my browser and logged in with `neo4j` and my password. The Neo4j Browser loaded correctly. To verify Bolt connectivity, I ran a small Python script using the Neo4j driver and `verify_connectivity()`; it reported success. With these checks complete, the Docker part of Stepâ€¯0 is finished and the environment is ready for developing the data-loading scripts.

```

This succinctly explains what you did and references the relevant Neo4j documentation for the `docker run` command and `NEO4J_AUTH` environment variable:contentReference[oaicite:5]{index=5}:contentReference[oaicite:6]{index=6}.
```

![alt text](report/image.png)

---

![alt text](report/image3.png)


## StepÂ 1 â€“ Generate synthetic data

The objective of this step is to create a small dataset of fake people and email exchanges, each email enriched with a text embedding. These data will be loaded into Neo4j in StepÂ 2.

1. **Create the dataâ€‘generation script.**  
   In the `src/` directory of your project, write a Python script called `generate_fake_emails.py`. The script will:
   - Generate about 25 fake people. Each person should have a unique `person_id`, a realistic name, a role (Founder, Engineer, Student, etc.) and an email address.  
   - Define several â€œintentâ€ categories (e.g. `warm_intro`, `mentorship_ask`, `investor_update`, `hiring_referral`, `product_feedback`, `bug_escalation`, `sales_outreach`, `collaboration`, `follow_up`, `reschedule_apology`). For each intent type, prepare a few subject lines and body templates.  
   - Generate 100 emails. For each email, choose a random sender and receiver (they must be different), select an intent and fill in the subject and body from the templates, assign a tone (`polite`, `formal`, `casual`, `urgent`) and create identifiers (`email_id`, `thread_id`). Timestamps can be recent UTC dates minus a random offset.  

2. **Compute embeddings for each email body.**  
   Install the `sentence-transformers` package (`pip install sentence-transformers`) and load the model `allâ€‘MiniLMâ€‘L6â€‘v2`. This model maps sentences and paragraphs into a 384â€‘dimensional dense vector space:contentReference[oaicite:0]{index=0}, which is ideal for semantic similarity. For each email body, call `model.encode(body).tolist()` to obtain a list of floats.  

3. **Save the data.**  
   Write the people list to `data/fake_people.json` and the emails list (including embeddings) to `data/fake_emails.json`. Verify that the email file contains exactly 100 entries and that each embedding list has lengthâ€¯384 (matching the modelâ€™s output:contentReference[oaicite:1]{index=1}).  

4. **Document your design choices.**  
   Note in your report why you chose the number of people and emails, the intent categories and templates, and why you selected the `allâ€‘MiniLMâ€‘L6â€‘v2` model (small and fast with 384â€‘dimensional embeddings). Recording these decisions will help explain your approach later.

After these tasks are complete and the JSON files are generated, StepÂ 1 is finished.

## Step 2 â€“ Load data into Neo4j

Step 2 focuses on importing the synthetic JSON data into your running Neo4j instance. The goal is to create a Person node for every person and an EMAILED relationship for every email, including all properties (subject, body, intent type, tone, timestamp, thread ID, and the text embedding). Follow these steps:

1. **Prepare a loading script.** In the src/ folder create a Python script named load_data_to_neo4j.py. The script should:

- Read the people and email JSON files from the data/ directory.
- Connect to Neo4j using the official driver (neo4j Python package) with the URI ```bolt://localhost:7687``` and your username/password. You can supply credentials via environment variables ```NEO4J_URI, NEO4J_USERNAME``` and ``NEO4J_PASSWORD``` or hardâ€‘code them in a small configuration dictionary. The Neo4j driver manual shows how to create a driver and verify connectivity.
- Use a single Cypher ```UNWIND``` to batch merge all Person nodes: for each entry in the people list, MERGE a node on its person_id and set its other properties ```(name, email, role)```.
- Use another ```UNWIND``` to batch merge ```EMAILED``` relationships: for each email, MATCH the existing sender and receiver nodes and MERGE the relationship by ```email_id```. Set all email properties, including the embedding list. Neo4j supports storing arrays of numbers on relationships.
- After loading, optionally query the database to count the number of Person nodes and ```EMAILED``` relationships to verify that all entities were inserted.

2. **Install the Neo4j driver. From your command prompt run:**

```Bash
pip install neo4j
```

This installs the official driver and its dependencies. You only need to install it once in your Python environment.

3. **Run the loading script. Execute the script from the project root:**

```Bash
python src/load_data_to_neo4j.py
```

The script will print how many people and emails it read, confirm a successful database connection, and report how many nodes and relationships were merged. In Neo4j Browser you can verify the counts by running:

```cypher
MATCH (p:Person) RETURN count(p) AS total_people;
MATCH ()-[r:EMAILED]->() RETURN count(r) AS total_emails;
```

You should see 25 people and 100 emailed relationships.

![alt text](report\visualisation.png)

4. **Record your observations.** In this report, briefly note whether the counts match expectations, and describe any issues encountered during loading. If something went wrong (e.g. connection error, mismatched data), record how you resolved it. This documentation will be useful later when explaining what you learned.

After you have successfully loaded the data into Neo4j and verified the counts, Step 2 is complete. The next step will involve creating a vector index on the embedding property of the EMAILED relationships and testing similarity queries.


> Step 2 completion:
![alt text](report/image4.png)

> Now verification:
![alt text](report/image-1.png)

Below is everything you need to complete Stepâ€¯3, including the code, the commands to run, and a Markdown section to add to your report.

---
 
## Stepâ€¯3

You can append the following section to your `neo4j_email_project_report.md` to capture all of Stepâ€¯3. It includes an overview, commands, verification steps and prompts for documenting your findings:

````
## StepÂ 3Â â€“ Create the vector index and run similarity queries

With the data loaded in StepÂ 2, StepÂ 3 sets up the vector search mechanism and verifies it works.  The purpose of this step is to:

1. **Create a vector index on the `embedding` property of the `EMAILED` relationship.**  A vector index allows Neo4j to efficiently find relationships with similar embeddings.  Because each emailâ€™s body embedding has 384 dimensions:contentReference[oaicite:0]{index=0}, we explicitly set the dimension and similarity function to â€œcosineâ€ when creating the index.
2. **Create supporting indexes on `sender_id` and `receiver_id`.**  Although not strictly required, having conventional Bâ€‘tree indexes on these properties speeds up the filtered similarity query.
3. **Run and test the similarity search queries.**  There are two queries to test: one that finds emails with similar communication style regardless of sender or receiver, and a second query that finds similar emails but filters by a specific sender/receiver pair.

### 3.1Â Create the vector index and support indexes

Open Neo4j Browser and run the following Cypher commands (you can paste the contents of `cypher/create_indexes.cypher` into the editor).  Each command is idempotent, meaning it can be run multiple times without error:

```cypher
// Create a vector index on the `embedding` property of EMAILED relationships
CREATE VECTOR INDEX emailed_embedding_idx IF NOT EXISTS
FOR ()-[r:EMAILED]-() ON (r.embedding)
OPTIONS { indexConfig: {
  `vector.dimensions`: 384,
  `vector.similarity_function`: 'cosine'
}};

// Conventional indexes on sender_id and receiver_id
CREATE INDEX emailed_sender_idx IF NOT EXISTS FOR ()-[r:EMAILED]-() ON (r.sender_id);
CREATE INDEX emailed_receiver_idx IF NOT EXISTS FOR ()-[r:EMAILED]-() ON (r.receiver_id);
````

Neo4j builds vector indexes asynchronously.  To confirm the index is ready, run:

```cypher
SHOW VECTOR INDEXES;
```

Look for a row where the name is `emailed_embedding_idx` and the state is `ONLINE`.  If it is `POPULATING`, wait a few moments and run the command again.  Once the index is `ONLINE`, proceed to the queries.

### 3.2Â Run the similarity search query

To find emails that â€œsound likeâ€ a given email, use the first query.  Set a parameter `emailId` with the ID of the seed email (for example, `email_010`) and run the following Cypher (the contents of `cypher/similarity_search.cypher`):

```cypher
MATCH ()-[seed:EMAILED {email_id: $emailId}]->()
WITH seed
CALL db.index.vector.queryRelationships(
  'emailed_embedding_idx',
  10,
  seed.embedding
) YIELD relationship AS rel, score
WHERE rel.email_id <> seed.email_id
WITH rel, score,
     startNode(rel) AS sender,
     endNode(rel) AS receiver
RETURN
  rel.email_id AS email_id,
  sender.name AS sender,
  receiver.name AS receiver,
  rel.subject AS subject,
  rel.intent_type AS intent_type,
  score
ORDER BY score DESC;
```

This query takes the embedding of the seed email, searches the vector index for the ten most similar `EMAILED` relationships (excluding the seed itself), and returns the matching email IDs along with their senders, receivers, subjects, intent types and similarity scores.

### 3.3Â Run the filtered similarity search query

The second query restricts results to a specific senderâ€“receiver pair.  It accepts three parameters: the email ID of the seed email, the sender ID and the receiver ID.  Here is the Cypher query (the contents of `cypher/filtered_similarity_search.cypher`):

```cypher
MATCH ()-[seed:EMAILED {email_id: 'email_010'}]->()
WITH seed
CALL db.index.vector.queryRelationships(
  'emailed_embedding_idx',
  5,
  seed.embedding
)
YIELD relationship AS rel, score
WHERE rel.email_id <> seed.email_id
RETURN
  seed.email_id AS source_email,
  seed.subject AS source_subject,
  seed.intent_type AS source_intent,
  rel.email_id AS similar_email,
  rel.subject AS similar_subject,
  rel.intent_type AS similar_intent,
  score
ORDER BY score DESC;
```

Before running the query, set the parameters in Neo4j Browser using the `:param` command.  For example:

![alt text](report/image7.png)

```cypher
:param emailId => 'email_010';
:param senderId => 'person_005';
:param receiverId => 'person_012';
```

Then paste and run the query.  Because we fetch 50 candidate relationships from the index and then filter them, there is a greater chance of finding matches for the specified sender/receiver.  If fewer than ten matches exist, the query will return all available matches.

### 3.4Â Verify the results and document observations

After running each query, review the results:

* The **similarity search** should return emails that belong to the same or similar intent categories as the seed email.  For example, if the seed email is a polite followâ€‘up, the results should include other followâ€‘ups or reminders, not random investor updates.
* The **filtered search** should return only emails where the sender and receiver match the specified IDs.  If no results appear, doubleâ€‘check the parameters and the data to ensure the pair exists.  You can also relax the filter to test that the query logic works.


![alt text](report/image6.png)

## StepÂ 4 â€“ Reflection and Lessons Learned

During this project I modeled people as nodes and individual email messages as relationships (`EMAILED`). Placing the embedding on the **edge** rather than the person node captured the tone and intent of each communication instead of a static â€œperson profile.â€ This made it possible to search for similar conversations, regardless of who was involved. The ability to store and index a 384â€‘dimensional embedding vector for each email was crucial

Creating a vector index (`emailed_embedding_idx`) on the `embedding` property allowed Neo4j to efficiently search across all email relationships using cosine similarity. Without this index, vector comparisons would be slow over large datasets. I also created conventional indexes on `sender_id` and `receiver_id` to speed up the filtered search queries. Running both the unfiltered and filtered similarity queries showed that emails clustered by communication style: followâ€‘up messages and reminders ranked together, whereas investor updates clustered separately. This demonstrated that the embeddings captured meaningful semantic patterns.

The main challenge was learning Neo4jâ€™s vector index syntax and understanding why relationship properties are the right place for embeddings. Once the index was online and the queries executed correctly, the results validated the design: similar emails were retrieved even when the senders and receivers differed. This approach could extend to larger datasets for discovering patterns in communication.



If you want to come back to this project later or start it over from scratch, you have a couple of options depending on whether you need a clean database or just want to pick up where you left off:

### To restart the Neo4j database fresh

1. **Stop and remove the existing container:**
   In a terminal, run:

   ```bash
   docker stop neo4j-email-sim
   docker rm neo4j-email-sim
   ```

   This stops and deletes the container so you can start anew.

2. **Start a new Neo4j container:**
   Recreate the database with your desired password. For example:

   ```bash
   docker run --name neo4j-email-sim \
     --publish=7474:7474 --publish=7687:7687 \
     --env NEO4J_AUTH=neo4j/YOUR_SECURE_PASSWORD \
     --detach neo4j:5
   ```
   docker run --name neo4j-email-sim --publish=7474:747 --publish=7687:7687 --env NEO4J_AUTH=neo4j YOUR_SECURE_PASSWORD --detach neo4j:5

   If you want your data to persist across restarts, add a volume mount (e.g. `--volume "$HOME/neo4j_data:/data"`). Without a volume, the data is wiped each time you remove the container.

3. **Regenerate or reuse your data:**

   * If you want to create new synthetic data, run:

     ```bash
     python src/generate_fake_emails.py
     ```

     This will overwrite `data/fake_people.json` and `data/fake_emails.json` with fresh content.
   * Or, keep the existing JSON files if youâ€™re happy with them.

4. **Load the data into Neo4j:**
   Run:

   ```bash
   python src/load_data_to_neo4j.py
   ```

   This will insert the people and email relationships into your fresh database.

5. **Recreate the indexes and run the queries:**

   * In Neo4j Browser, run the statements from `create_indexes.cypher` to rebuild the vector index and B-tree indexes.
   * Then execute the queries from `similarity_search.cypher` and `filtered_similarity_search.cypher` as needed.

### To continue working with your existing data

If you mounted a volume for `/data` when you started the container (e.g. `--volume "$HOME/neo4j_data:/data"`), then stopping and starting the container (`docker stop neo4j-email-sim` and `docker start neo4j-email-sim`) will retain your data. You can simply restart the container and your data and indexes will still be there; no need to reload.

In summary, to â€œrestartâ€ the project you either recreate the Neo4j container and rerun your scripts, or start the existing container again if you used a persistent volume. All of your Python scripts and `.cypher` files remain unchanged in the project directory, so you can reuse them whenever you need to spin the system up again.


### generate_fake_emails.py:
> flow
```
generate_fake_emails.py
        â†“
creates fake people
        â†“
creates fake emails
        â†“
embeds email body text
        â†“
saves data/fake_people.json
        â†“
saves data/fake_emails.json
        â†“
load_data_to_neo4j.py uses these files later

```

### load_data_to_neo4j.py
```
1. Import libraries
2. Define function to load Person nodes
3. Define function to load EMAILED relationships
4. Read fake_people.json
5. Read fake_emails.json
6. Connect to Neo4j
7. Verify connection
8. Open session
9. Load people
10. Load emails
11. Count nodes and relationships
12. Print result
13. Close driver
```

### Intro:
![alt text](report/image01.png)

<br>
<br>
<br>

---
---

<br>
<br>
<br>
You have already done the **starter layer**. Now stop collecting fundamentals. Your next target should be:

**Neo4j + Python + Vector Search + GraphRAG + LangChain/LangGraph production usage.**

Neo4j GraphAcademy currently has free self-paced courses, including advanced Cypher, Python app building, LangChain, GraphRAG, MCP, Aura production, and GDS courses. ([graphacademy.neo4j.com][1])

## 1. Your next Neo4j course order

Do these in this order:

| Priority | Course / Topic                                                   | Why it matters                                                                                                                    |
| -------- | ---------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| 1        | **Intermediate Cypher Queries**                                  | You need to become fast with real-world pattern matching, `WITH`, `UNWIND`, subqueries, path queries, and query composition.      |
| 2        | **Cypher Aggregations**                                          | Important for analytics-style queries: counts, grouping, ranking, summaries.                                                      |
| 3        | **Cypher Indexes and Constraints**                               | This is where Neo4j becomes production-grade. You must know when queries are slow because the graph is badly indexed.             |
| 4        | **Building Neo4j Applications with Python**                      | You work in Python, so this is non-negotiable. Learn transactions, sessions, result handling, and parameterized queries properly. |
| 5        | **Get Started with Graph Data Science**                          | This connects graph DB with ML: PageRank, similarity, communities, link prediction, node embeddings.                              |
| 6        | **Path Finding with GDS**                                        | Very useful for recommendation, routing, â€œwho can connect me to whomâ€ type projects.                                              |
| 7        | **Using Neo4j with LangChain**                                   | Directly relevant to your plan. Learn how LangChain uses Neo4j as vector store, graph retriever, and Cypher query tool.           |
| 8        | **Build a Neo4j-backed Chatbot using Python**                    | This gives you an end-to-end mini GraphRAG app with Neo4j + LangChain + Streamlit.                                                |
| 9        | **Building Knowledge Graphs with LLMs**                          | Learn how to extract entities/relations from unstructured text into graph form.                                                   |
| 10       | **Constructing Knowledge Graphs with Neo4j GraphRAG for Python** | This is the serious Python + LLM + Neo4j part.                                                                                    |
| 11       | **Developing with Neo4j MCP Tools**                              | Useful later for AI-agent tooling and MCP-server style integration.                                                               |
| 12       | **Aura in Production**                                           | Learn backup, monitoring, restore, deployment habits.                                                                             |

GraphAcademy lists several of these directly: Using Neo4j with LangChain, Neo4j-backed chatbot using Python, knowledge graph construction, vector indexes, GraphRAG for Python, MCP tools, intermediate Cypher, aggregations, indexes/constraints, Aura production, and GDS. ([graphacademy.neo4j.com][2])

## 2. Neo4j docs you should actually read

Do **not** read the whole documentation linearly. That is a trap. Read these sections as working references:

### Core Neo4j

Read these properly:

1. **Cypher Manual**

   * `MATCH`, `MERGE`, `CREATE`, `WITH`, `UNWIND`
   * subqueries
   * variable-length paths
   * shortest paths
   * aggregations
   * indexes and constraints

Variable-length path patterns and path matching are especially important for graph-style thinking. Neo4jâ€™s Cypher manual documents fixed paths, variable-length paths, shortest paths, and non-linear graph patterns separately. ([Graph Database & Analytics][3])

2. **Query tuning**

   * `EXPLAIN`
   * `PROFILE`
   * execution plans
   * scans vs seeks
   * Cartesian products
   * memory-heavy operators

Neo4jâ€™s query tuning docs explain that Cypher queries are executed through query plans, and understanding operators is key to making queries efficient. ([Graph Database & Analytics][4])

3. **Python Driver Manual**

   * connection handling
   * parameterized queries
   * sessions
   * transactions
   * concurrent transactions
   * performance recommendations

The official Python driver docs cover installation, connectivity, query execution, transactions, concurrent transactions, and performance recommendations. ([Graph Database & Analytics][5])

4. **Vector Indexes**

   * node vector indexes
   * relationship vector indexes
   * similarity functions
   * hybrid vector + full-text search
   * metadata filtering

Neo4j vector indexes support similarity search and can be combined with full-text search for hybrid retrieval. ([Graph Database & Analytics][6])

Very important: your embedding dimension must match the vector index dimension. You used `all-MiniLM-L6-v2`, so `384` dimensions was correct. Neo4jâ€™s GraphRAG Python docs explicitly warn that vector index dimensions must match embedding dimensions. ([Graph Database & Analytics][7])




[1]: https://graphacademy.neo4j.com/ "Free, Self-Paced, Hands-on Online Training 
\| Free Neo4j Courses from GraphAcademy"
[2]: https://graphacademy.neo4j.com/categories/ "All Courses
\| Free Neo4j Courses from GraphAcademy"
[3]: https://neo4j.com/docs/cypher-manual/current/patterns/?utm_source=chatgpt.com "Patterns - Cypher Manual"
[4]: https://neo4j.com/docs/cypher-manual/current/planning-and-tuning/?utm_source=chatgpt.com "Query plans and query tuning - Cypher Manual"
[5]: https://neo4j.com/docs/python-manual/current/ "Build applications with Neo4j and Python - Neo4j Python Driver Manual"
[6]: https://neo4j.com/docs/cypher-manual/current/indexes/semantic-indexes/vector-indexes/ "Vector indexes - Cypher Manual"
[7]: https://neo4j.com/docs/neo4j-graphrag-python/current/ "GraphRAG for Python â€” neo4j-graphrag-python  documentation"
[8]: https://neo4j.com/docs/graph-data-science/current/algorithms/?utm_source=chatgpt.com "Graph algorithms - Neo4j Graph Data Science"
[9]: https://neo4j.com/docs/graph-data-science/current/introduction/?utm_source=chatgpt.com "Introduction - Neo4j Graph Data Science"
[10]: https://neo4j.com/labs/genai-ecosystem/langchain/?utm_source=chatgpt.com "LangChain Neo4j Integration - Neo4j Labs"
[11]: https://docs.langchain.com/oss/python/integrations/vectorstores/neo4jvector "Neo4j vector index integration - Docs by LangChain"
[12]: https://docs.langchain.com/oss/python/langchain/tools?utm_source=chatgpt.com "Tools - Docs by LangChain"
[13]: https://docs.langchain.com/oss/python/langchain/retrieval?utm_source=chatgpt.com "Retrieval - Docs by LangChain"
[14]: https://docs.langchain.com/oss/python/langgraph/overview "LangGraph overview - Docs by LangChain"

