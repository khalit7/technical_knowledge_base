# Plan, written before any run (25 December 2026)

Model: Qwen3.5-4B (revision 851bf6e8), the course's small model. It can read pictures. Thinking off, temperature 0.7, one RTX 5090, vLLM. Nothing is sent anywhere: the form, the shop and the supplier are invented, and no network is used.

## A. One form, seen in two ways (screen/)
**Question.** Does the same model fill in the same form better when it sees a picture or a tree of named parts, and what does each cost?
**Page.** `form.html`, 1280 x 800 pixels: ten products with a minus and a plus button, four delivery days, "Place order", "Clear the form". Clicks only.
**Three ways of seeing.** `picture`: the screen as an image; the model answers with a point. `tree`: Chrome's accessibility tree of the same screen as text; the model answers with the number of a part. `bare`: the same tree after the names of the plus and minus buttons are taken away (a common fault of real pages; the picture is the same).
**Tasks.** 20 orders that need 3, 5, 8, 11 or 14 clicks, four of each; 6 other orders for practice. Settings and wording are chosen on the practice orders only. Five tries for each order and each way: 100 tries a way.
**A turn.** The model sees the task, its own clicks so far, and only the newest screen. One click per turn. The try ends with "Place order" or after twice the needed clicks plus 6.
**Counted.** Solved: the order that was placed is exactly the wanted one. A right click brings the form nearer to the wanted order (or places it when it is right). Also: tokens read and written; tries with a wrong click that were solved all the same.
**Chains.** From the share p of right clicks among all clicks made on the way: p to the power of the needed clicks, against the share solved, for each length. Expected before the runs: real tries do not follow the formula, because a wrong click can be seen and repaired, and because mistakes are not independent.
**What counts as a difference.** Tries of one order belong together: orders are drawn (20 at a time, 10,000 times). A range that contains 0: cannot tell.

## B. A clock (wake/)
**Question.** What does a day of wake-ups look like, and what does the agent need to keep between them?
**World.** The shop kiosk. 48 wake-ups a day, one every 30 minutes. Each shows the shelf, computed from the recorded sales of kiosk's journal. Standing order: "fewer than 5 left: order, up to 20, each product once". In each day three products fall below 5. Practice day: 3 March; test days: 2, 4, 5 and 6 March, three runs each: 12 days a way.
**Three ways.** `nothing`: it keeps nothing between wake-ups. `notes`: a file that the model may rewrite. `list`: the program writes down each order and shows the list.
**Counted.** Orders that were wanted, orders made again, orders not wanted; quiet wake-ups among those with nothing to do; tokens.
**Computed, no run.** How many wake-ups a single line of code could have answered.

Anything found by looking afterwards is called that.

## Changed after the practice runs, before any test run (22:03)
- Form: a point is one value `[x, y]` (asked for two values, the model often wrote both into one); each click carries a few words on what it is for, shown in the list of its own clicks; the rules say what a click does and to compare before placing.
- A fourth way, `large`: the same picture at twice the width and height (2560 x 1600). On practice the small picture's clicks often missed the 36-pixel buttons.
- Clock: the rule is written more plainly ("4 or fewer", "5 or more is enough"; on practice the model also ordered at 5), and with notes or a list it is told not to order again. A fourth way, `code`: the program compares the numbers itself and asks the model only when a product is newly low; it shows only that product.

## During the runs
- The first hold of the card (22:00) ended 12 tries early (try 5 of the four longest orders, three ways); they were made in a second hold at 22:43.
