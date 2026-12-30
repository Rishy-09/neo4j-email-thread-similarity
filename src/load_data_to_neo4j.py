# src/load_data_to_neo4j.py

from neo4j import GraphDatabase
import json
import os
from pathlib import Path


def load_people(tx, people):
    """
    Merge Person nodes into Neo4j.
    Each person dictionary must have keys: person_id, name, email, role.
    """
    tx.run(
        """
        UNWIND $people AS person
          MERGE (p:Person {person_id: person.person_id})
          SET p.name  = person.name,
              p.email = person.email,
              p.role  = person.role
        """,
        people=people,
    )


def load_emails(tx, emails):
    """
    Merge EMAILED relationships into Neo4j.
    Each email dictionary must have sender_id, receiver_id, email_id, subject,
    body, intent_type, tone, timestamp, thread_id, embedding.
    """
    tx.run(
        """
        UNWIND $emails AS email
          MATCH (sender:Person {person_id: email.sender_id})
          MATCH (receiver:Person {person_id: email.receiver_id})
          MERGE (sender)-[r:EMAILED {email_id: email.email_id}]->(receiver)
          SET r.subject     = email.subject,
              r.body        = email.body,
              r.intent_type = email.intent_type,
              r.tone        = email.tone,
              r.timestamp   = email.timestamp,
              r.thread_id   = email.thread_id,
              r.sender_id   = email.sender_id,
              r.receiver_id = email.receiver_id,
              r.embedding   = email.embedding
        """,
        emails=emails,
    )


def main():
    # Read data from JSON files
    project_root = Path(__file__).resolve().parents[1]
    people_file = project_root / "data" / "fake_people.json"
    emails_file = project_root / "data" / "fake_emails.json"

    people = json.loads(people_file.read_text("utf-8"))
    emails = json.loads(emails_file.read_text("utf-8"))

    # Configure connection
    # Bolt is Neo4j's database connection protocol.
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USERNAME", "neo4j")
    password = os.getenv("NEO4J_PASSWORD")

    if not password:
        raise RuntimeError(
            "NEO4J_PASSWORD is not set. Configure it as an environment variable before running."
        )

    driver = GraphDatabase.driver(uri, auth=(user, password))
    driver.verify_connectivity()

    with driver.session() as session:
        # Write person and email data in separate transactions
        session.execute_write(load_people, people)
        session.execute_write(load_emails, emails)

        # Optional: Verify counts
        result = session.run("MATCH (p:Person) RETURN count(p) AS count").single()

        nodes_count = result["count"] if result else 0

        result = session.run(
            "MATCH ()-[r:EMAILED]->() RETURN count(r) AS count"
        ).single()

        rels_count = result["count"] if result else 0
        print(
            f"Database now contains {nodes_count} Person nodes and {rels_count} EMAILED relationships."
        )
    driver.close()


if __name__ == "__main__":
    main()

