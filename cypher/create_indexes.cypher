// Create the vector index on the EMAILED relationship's embedding property
CREATE VECTOR INDEX emailed_embedding_idx IF NOT EXISTS
FOR ()-[r:EMAILED]-() ON (r.embedding)
OPTIONS { indexConfig: {
  `vector.dimensions`: 384,
  `vector.similarity_function`: 'cosine'
}};

// Indexes on sender_id and receiver_id for filtering
CREATE INDEX emailed_sender_idx IF NOT EXISTS FOR ()-[r:EMAILED]-() ON (r.sender_id);
CREATE INDEX emailed_receiver_idx IF NOT EXISTS FOR ()-[r:EMAILED]-() ON (r.receiver_id);