# Lesson 8, expert check of the final polish

The author's change list is complete. Printed code compared and compiled, not re-run (no Docker).

## Errors

1. **Section 6: a repeat after the key has expired charges twice.** Stripe treats a key reused after removal as a new request. As written, the service always calls the card company first, so this happens even when the row is stored, and `ON CONFLICT DO NOTHING` hides it. Replace "So the service first calls ... 24 hours)." with:
   "So the service first looks for its row, and if there is one, answers from it. If not, it calls the card company with the saga's id as the idempotency key, then stores the row. If it dies in between, a repeat gets the first answer back, not a second charge, while the key is kept (at Stripe, at least 24 hours). After that, look the charge up at the card company before calling again."

2. **Section 7: "with an outbox row for each, so that neither holds up the other".** Rows alone are not enough: section 5's relay marks nothing if one send in the batch fails, so a dead service blocks both. Fix: "with an outbox row and a relay loop of its own for each, so that neither holds up the other."

## Doubtful but defensible

- **Section 6, refund:** same gap, and it needs its own key (Stripe rejects a key reused with different parameters).
- **Section 5, deleting `counted` ids:** safe; "every copy of the event" is more exact than "the event".
- **Section 4:** cutting "(Saving first would lose them.)" removed the only reason for the order.

## Checked and correct

- **Section 6, other crash points:** safe while the key lives; a simultaneous second worker gets a 409 and repeats with the same key. The e-mail sentence is right.
- **Kafka 4.1 docs:** offsets.retention.minutes, auto.offset.reset, session.timeout.ms (classic protocol only, the default) and group.instance.id. Section 2's "at least" is right.
- **Runs:** planned join 5.95 to 8.96 s; 18.2 s when saving every event; 1,060 + 154 = 1,214.
- **Section 5's pieces:** in order, valid when joined, and the lab code's logic apart from the omissions src/README.md states.
- **Section 7's verdict:** agrees with sections 2 to 5 and the summary once error 2 is fixed.
- **Other cuts:** no definition lost.
