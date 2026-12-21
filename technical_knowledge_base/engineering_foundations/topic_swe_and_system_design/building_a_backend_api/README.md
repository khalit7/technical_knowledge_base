# Building a backend API: requests, handlers and concurrency

Notion: https://app.notion.com/p/3c65c17b0d0d8190ade6c34e8f653e79 (child of Topic: swe-and-system-design)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_swe_and_system_design/building_a_backend_api/

Lesson 1 of the SWE and system design course (plan: `../src/course.md`, row 1), rebuilt in place on 2026-12-20 from the earlier "Building a backend API: request lifecycle, data layer, async and workers, shutdown". Interactive page: `index.html`, built with `bash src/build.sh` (how it was built and checked: `src/README.md`).

What it teaches, on the course's app (v1, data in memory) run in Docker: routes and handlers (validation, errors and auth in a clause each, OWASP's API risks briefly); concurrency and the holding rule; the event loop; a blocking call in an async handler; worker processes and the GIL; streaming responses; containers; graceful shutdown on SIGTERM. Every number is measured by this page's runs (`src/lab/`) or quoted from the course world or a dated source. The data layer (pools, transactions, N+1, SQL injection) moved to lesson 2, The database behind a service; the API contract stays with Service APIs, HTTP, Auth and Streaming and real-time. Tabs: Reading (47 min, plus 12 in closed asides), Advanced (A1 to A10), Further reading. No child pages, databases or video.
