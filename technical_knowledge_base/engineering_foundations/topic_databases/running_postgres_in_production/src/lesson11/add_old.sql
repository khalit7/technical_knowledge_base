UPDATE credits
SET balance = credits.balance + credits_old.balance
FROM credits_old
WHERE credits_old.user_id = credits.user_id;
