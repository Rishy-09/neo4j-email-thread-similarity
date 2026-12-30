//same as above but filters on sender/receiver
MATCH ()-[seed:EMAILED {email_id: $emailId}]->()
WITH seed
CALL db.index.vector.queryRelationships(
  'emailed_embedding_idx',
  50,
  seed.embedding
) YIELD relationship AS rel, score
WHERE rel.email_id <> seed.email_id
  AND rel.sender_id   = $senderId
  AND rel.receiver_id = $receiverId
WITH rel, score,
     startNode(rel) AS sender,
     endNode(rel)   AS receiver
RETURN
  rel.email_id   AS email_id,
  sender.name    AS sender,
  receiver.name  AS receiver,
  rel.subject    AS subject,
  rel.intent_type AS intent_type,
  score
ORDER BY score DESC
LIMIT 10;