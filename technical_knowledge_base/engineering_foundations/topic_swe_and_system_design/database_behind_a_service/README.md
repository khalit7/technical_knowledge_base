# The database behind a service: SQL, transactions and pools

Notion: https://app.notion.com/p/43d5c17b0d0d814589b9c615e4503d7e (child of Topic: swe-and-system-design). Lesson 2 of the SWE and system design course (plan: `../src/course.md`, row 2).

What it teaches: tables, keys and SQL on the app's schema; indexes and query plans; transactions and atomicity; isolation and the lost update with three fixes; connection pools and the pool rule; migrations on a busy table. Each is measured on the app (the course world's core stack and a page-local lab copy of the app). SQL in depth, storage, isolation internals and Postgres operations stay with the Databases topic. It takes over the data-layer section of `../building_a_backend_api/` (kept in this page's Advanced tab). Built with `bash src/build.sh`; how it was built: `src/README.md`.
