# The maths of diffusion and flows

Notion: https://app.notion.com/p/3f05c17b0d0d81aa9857eb5fa1bac530 (child of Topic: math)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_math/variational_inference_and_generative_models/

Lesson 21 of the math course, the last of Part 7 and of the numbered lessons; a wider one, no core lesson needs it. Prerequisite: lesson 20 (Latent variables and the ELBO). Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`).

A network is trained to say how much noise was added; why does it end up as a generator? One number (a pause that is -5 or 10) carries the noising process, the best noise guess, the score and Tweedie's formula, the DDIM walk back, the diffusion ELBO, guidance and flow matching, each with an exact answer. Build it trains a small network on the noise task and generates with it. Closes Part 7 with a recap and one problem.

Advanced tab: diffusion as a latent-variable model (a 3D stage), derivations D2 to D8 under their old names and anchors (normalising flows, the forward process, the diffusion ELBO, scores, DDIM, guidance, flow matching with two proofs), dated systems, common mistakes, and lines that send old links on to lessons 19 and 20. No child pages, databases or video.
