-- Charge message 8 (16 tokens x 2 credits = 32) exactly once, however often this statement is sent. PostgreSQL only:
-- the balance changes only when the insert added a row. Needs the table charges (by_hand.py, CHARGES).
WITH new_charge AS (
  INSERT INTO charges VALUES (8, 2, 32)
  ON CONFLICT (message_id) DO NOTHING
  RETURNING user_id, amount)
UPDATE credits SET balance = balance - new_charge.amount
FROM new_charge WHERE credits.user_id = new_charge.user_id;
