BEGIN;
SELECT user_id FROM credits
WHERE user_id IN (2, 3)
ORDER BY user_id FOR UPDATE;            -- both rows, smaller id first
UPDATE credits SET balance = balance - 20
WHERE user_id = 2 AND balance >= 20;
-- if the server answers UPDATE 0, he has too few credits: send ROLLBACK and stop here
UPDATE credits SET balance = balance + 20 WHERE user_id = 3;
COMMIT;
