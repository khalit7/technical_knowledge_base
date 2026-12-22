# Rank, projections and least squares

Notion: https://app.notion.com/p/43e5c17b0d0d81129126fcd5c0587d0f (child of Topic: math)

Lesson 7 of the Math course (plan: `../src/course.md`, row 7), a new page, and the first lesson of Part 3, What is inside a matrix.

What it teaches: what a matrix can reach, and the best answer when it cannot. Span, independence and rank (measured on the course's trained model, with the tolerance behind a measured rank); the closest point of a sheet; the normal equations; least squares found by a right angle and by a slope of 0; ridge, when two columns are almost the same. Then a fit in NumPy, checked against `lstsq` and PyTorch, that copies the trained model with one matrix. Tabs: Reading (the lesson), Advanced (basis and dimension, elimination, null space, the four subspaces, the softmax bottleneck, the projection matrix, QR, a straight line in three ways, what forming XᵀX costs, how the numbers were made), Further reading. Built with `bash src/build.sh`; how it was built: `src/README.md`.
