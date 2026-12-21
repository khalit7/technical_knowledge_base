# Testing: from unit tests to CI

Notion: https://app.notion.com/p/3c65c17b0d0d81548848e2ebdd2f63ee (child of Topic: swe-and-system-design). Lesson 3 of the SWE and system design course (plan: `../src/course.md`, row 3).
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_swe_and_system_design/testing_and_quality/

What it teaches: how you know the app still works after a change. Unit tests, test doubles, integration tests on a real Postgres in a container (testcontainers), property-based testing (Hypothesis finds a crash in the app's token check), fault injection on the model call, end-to-end tests and the test pyramid, coverage and mutation testing (the Mutation lab: 100% coverage, 16 of 23 planted bugs caught), flaky tests, and CI (the workflow run locally on three versions of the app). Each is measured on the course's app (`../src/world`). Reply quality (evals) is linked to the evaluation topic. Tabs: Reading (the lesson), Advanced (the earlier version's material, A1 to A14, and this lesson's run details, A15), Further reading. Built with `bash src/build.sh`; how it was built: `src/README.md`. No child pages, databases or video.
