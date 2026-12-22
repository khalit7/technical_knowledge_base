# Matrix gradients: Jacobians and vector-Jacobian products

Notion: https://app.notion.com/p/43e5c17b0d0d81a982d2cb7550f5ceae (child of Topic: math)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_math/matrix_gradients/

Lesson 6 of the Math course (plan: `../src/course.md`, row 6), a new page and the last lesson of Part 2, Learning.

What it teaches: how to find the gradient of a whole layer and get its shape right. The Jacobian (softmax's, in numbers), the vector-Jacobian product and why nobody builds the table, the gradient of a linear layer for a batch derived entry by entry, the shape rule and where it fails, broadcasting backwards, layer norm derived on four numbers, and forward mode; then four backward functions in NumPy checked against PyTorch, also on the course's trained model. It closes Part 2 with a recap and one problem. Tabs: Reading (the lesson), Advanced (sections A1 to A7: every layer gradient of a transformer with a derivative workbench, layouts, both modes measured, the trace trick, Hessian-vector products, einsum; taken over from lesson 5's page), Further reading. Built with `bash src/build.sh`; how it was built: `src/README.md`.
