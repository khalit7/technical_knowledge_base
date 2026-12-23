Can it be published: **yes**.

No real error in the changed passages, and every polish passage is on the page. By reading and arithmetic, without new runs, I checked:
- the circle (ages 5, 6, 7; the figure agrees), "3 million left", and 23 days (23.1);
- the failed archive copy and the replication slot (both true with the default settings);
- the agent's SET, and the repair that cannot run twice.

One true and useful point was lost; put it back (not a blocker), because readers copy this code:
OLD "(Our pool is a plain queue. A real one, from psycopg or SQLAlchemy, also replaces broken connections and limits the waiting.)"
NEW "(Our pool is a plain queue, and it loses a connection when the code raises an error. A real one, from psycopg or SQLAlchemy, takes it back, replaces broken connections and limits the waiting.)"
