# Sources of the "At scale" and "In an interview" boxes (lesson 3), checked word for word 2026-12-21

Each quote was fetched with curl from the URL and found verbatim in the page text (tags stripped) on 2026-12-21.

1. Google's continuous integration (section 9). Software Engineering at Google (Winters, Manshreck and Wright, O'Reilly, 2020), chapter 23, "Continuous Integration". https://abseil.io/resources/swe-book/html/ch23.html
   - "Every day it is responsible for handling more than 50,000 unique changes and running more than four billion individual test cases."
   - "TAP must evaluate so many changes a day (more than one a second) that it can no longer run every test on every change."
   - "Empirically, a change that passes the presubmit has a very high likelihood (95%+) of passing the rest of the tests"
   - "Our general rule of thumb is: only fast, reliable ones."
2. Amazon S3's ShardStore (section 4). Bornholt et al., "Using Lightweight Formal Methods to Validate a Key-Value Storage Node in Amazon S3", SOSP 2021. https://www.amazon.science/publications/using-lightweight-formal-methods-to-validate-a-key-value-storage-node-in-amazon-s3
   - "develops executable reference models as specifications to be checked against the implementation."
   - "Our work has prevented 16 issues from reaching production, including subtle crash consistency and concurrency problems"
   (The abstract does not use the words "property-based testing"; the page says only what the abstract says.)
3. Google's flaky tests (section 8): Micco, Google Testing Blog, 2016-05-27 (facts_checked.json 1a, 1b).
4. Google's mutation testing in code review (section 7): Petrovic, Ivankovic, Fraser, Just, 2021 (facts_checked.json 5b, 5c).
5. Google's 70/20/10 (section 6): Wacker, Google Testing Blog, 2015-04-22 (facts_checked.json 7b).
6. Google's test sizes (section 1): Software Engineering at Google, chapter 11 (facts_checked.json 8d).
7. Prefer real, then fake (section 2): Software Engineering at Google, chapter 13 (facts_checked.json 8c).
8. httpx's ASGI transport collects the whole response body before returning it (section 5): httpx 0.28.1,
   httpx/_transports/asgi.py, handle_async_request (body_parts collected while the app runs; the Response is built
   after `await self.app(...)` returns). Read in the installed package 2026-12-21.
9. Hypothesis derandomizes on CI (section 9): facts_checked.json 11d; checked 2026-12-21 on Hypothesis 6.177.1:
   with CI=true, settings().derandomize is True and the profile is "ci"; without it, False.
