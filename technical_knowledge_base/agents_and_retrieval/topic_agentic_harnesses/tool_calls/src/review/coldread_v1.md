# Cold read of lesson 1, text v1

Read: l0.txt (summaries), text_v1.txt. Nothing else. "Main" = main line, "aside" = closed box.

## 0. Opening: "The model asks for a file, and no program understands it"
1. LOST AT: None. (Main.)
2. UNEXPLAINED: the eight "core ideas" are bare names here ("End mark", "Round trip", "API fields"); acceptable as a list to come. "API" is explained in a clause.
3. EXPLAIN BACK: A model only writes text, yet lesson 0 said that a program "reads" what it wants. The smallest task is a wrong output of format_money. Told in plain words that it may ask for files, the model wrote five different sentences for the same wish. A person understands all five, but a program needs one exact thing, the file name. The lesson asks how text becomes an action.
4. QUESTIONS:
   - "Lesson 0 passed quickly over one step": did finch in lesson 0 already use the solution that comes now?
   - "Which rule gets that name out of all five": all five put `kiosk/money.py` in backticks first; why would "take the first name in backticks" not do? (Section 1 answers.)
5. MISCONCEPTION: that the model already has access to the files because we told it so.
6. FOLLOW: 5

## 1. Plain words
1. LOST AT: None that stops. Small stumble, main: "In the other 74 the program stands still or opens nothing." The two halves sound like the same thing, and 74 is not connected with the 55 replies above that name no file (what are the other 19?).
2. UNEXPLAINED: "Wordings were settled on ten other tasks" (which wordings, settled how?); "RATES dictionary" (example only, harmless).
3. EXPLAIN BACK: The same plain words were given for 46 tasks, five times each, and the 230 first replies kept. 55 name no file; 175 name one, in 175 different sentences. A name may be an explanation and not a request. The rule "open the first file named" finds a real project file in 156 of 230, without knowing whether it was meant. So one agrees on a form and does not try to understand every sentence. Could not write: how the 74 splits.
4. QUESTIONS:
   - "or a second model that reads the first one's sentences. Both keep the guessing.": how bad would that be? It was not measured, only asserted.
   - "nobody knows if that was meant": what harm is there in opening a file that was not asked for?
5. MISCONCEPTION: that 156 of 230 (68%) is a success rate to compare with the 119 and 229 of the next section; then "our own form" looks worse than plain words.
6. FOLLOW: 5

## 2. Tool call
1. LOST AT (main): "The range answers: how far could this share move if we had drawn 46 other tasks of the same kind?" No range has been mentioned in this lesson yet: the table that has the column comes after this paragraph, and "this share" has no share before it (only counts). I had to read on, look at the table and come back.
2. UNEXPLAINED: "The range" (before the table; lesson 0's summary defines it, this text does not refer to it); "Five replies to one task belong together, so whole tasks are drawn" (drawn how, and why does belonging together lead to that?); "usable calls" (in the table; defined only in the figure caption as "one readable call, a tool that exists, the right argument"); "structured form", "trained calls" (aside).
3. EXPLAIN BACK: A tool call is text in an agreed form with a tool's name and its arguments. The program finds the form, reads the JSON and looks at the name. With a form of our own described to the model, 119 of 230 first replies held a usable call; with the form it was trained on, 229. The share is usable first replies divided by 230; the gain is 48 points, range 39 to 57. A call is text that the model learnt to write. Could not write: how the range is computed in steps, and what exactly the model was told in the first version (the description of our form is never shown).
4. QUESTIONS:
   - "We describe the line in the message to the model": what did we say? Without it I cannot judge 119 (the aside gives scores of four wordings, but no wording).
   - "the model announces 'I will read the file' and stops": why does it stop there when it has been told the form?
   - "So use the form your model was trained on": how do I find out that form? (Section 3 answers by the chat template, without saying that this is the answer.)
   - The aside says that two things changed at once (form and longer instructions), while the main line says "The gain of the second form over the first": which of the two made the gain?
5. MISCONCEPTION: that the model writes the trained form by itself, without being told anything; the main line of this section does not say that the second version also got instructions.
6. FOLLOW: 4

## 3. Tool description
1. LOST AT (main): "On the right is the finished text for our question about format_money, exactly as the model reads it." "Our question" so far ended in "Please fix it."; the text shown ends in "Which line is wrong?". The change is not announced until section 7 ("The question this time"). I checked back whether I had misread.
2. UNEXPLAINED: "system" after the first <|im_start|> (lesson 0 calls this standing text, not connected here); "<think>" explained only below the figure; "XML tags" (known to an engineer); "suffix" in the makers' text.
3. EXPLAIN BACK: A tool description is text with name, purpose and arguments, put before the task every time. We write it as JSON; a JSON Schema part says which fields there must be. The chat template, a file that comes with the model, turns messages and tools into one text. The cost of the tool: 317 tokens with it minus 44 without it = 273, read again for each reply. The model never sees the Python function, only the description. All of this I could write.
4. QUESTIONS:
   - "they are read again for each reply": is it really worked through again each time, and does that make it slow? ("Lesson 6 follows that bill" defers it honestly.)
   - "The recipe for that is the chat template": who applies it, my program or the server? In section 7 it turns out to be the server; here nobody is named.
   - "So one small tool and the instructions around it take 273 tokens": what would a second tool add, 273 again or only its own line?
   - "do not tell the user about function calls" stands in the makers' text; is what I see in chat products then hidden on purpose?
5. MISCONCEPTION: that the JSON in tools.json connects to the Python function (that the description makes the function callable).
6. FOLLOW: 4

## 4. End mark
1. LOST AT (main): "In 201 of the 229 the model also made further calls that way, one after the other, with nobody answering." "That way" points to the messages in somebody else's name, but those occurred in only 186 of the 229. How can 201 have done it "also" and "that way"? I could not make the two numbers fit.
   Second stop (main): "In 24 of the 179 replies with a call the model wrote a RESULT itself." In section 2 our own form gave 119 usable calls. Where do 179 come from? Nothing says that this was another run or another way of counting.
2. UNEXPLAINED: "<|endoftext|>" in the example (a second mark? why did it not end the text?); "special token" (what is special: shown later in a caption, "single tokens made for this purpose"); "Agents used to be built as one running text" (no name, no source); "A7 in Advanced".
3. EXPLAIN BACK: The model writes token after token; the server asks for the next until the end mark appears. The call has 28 tokens and the 29th is the end mark. If the server ignores it, the model goes on and writes the person's part or, in a running text, an invented result, which it then believes. Loop: (1) server asks for the next token; (2) the token is added to the text; (3) is it the end mark (or a stop text, or the length limit)? then stop, else back to 1. The program uses nothing that stands after a call. Could not write: how the 186 and the 201 relate; what "a call" means in the 179.
4. QUESTIONS:
   - "the program never uses anything that stands after a call": what about a second call after the first? Section 8 says that 184 of 230 first replies held several.
   - "all 229 calls were the last thing in the reply": same doubt, one call per reply or several?
   - "The model reads its own words like all others": is the problem solved once the end mark is obeyed, or can it still invent a result inside its message?
5. MISCONCEPTION: that the model itself stops, or "waits" for the result, at the end mark. (The text says that the server stops; section 6 adds that nothing waits.)
6. FOLLOW: 3

## 5. Reading a call
1. LOST AT (main): "If all four are answered with yes, the program runs its own Python function with the model's values." For read_file I can see how "Can it be done?" is checked first. The next paragraph brings in edit_file and run_command: how can a program know before running a command whether it can be done? The order "four questions, then run" had to be guessed for those.
2. UNEXPLAINED: "calls that the program took up" (taken up = found? carried out? the table counts calls of tools that do not exist among them); "wrong arguments" of 12 (missing, extra or badly typed?); "its page is the one on sampling" (aside). edit_file and run_command are explained only by half a clause and by name; enough here.
3. EXPLAIN BACK: Steps: (1) look for the agreed form; none means an ordinary answer, stop; (2) is there a tool of that name? (3) are the arguments exactly the needed ones? (4) can it be done? (5) four times yes: run the function; a no at 2 to 4: write an error message in the place of the result. The model reads the error and can write a better call. In whole runs, of 4,136 calls 131 named no real tool, 12 had wrong arguments and 214 could not be done. After a wrong name the next call always named a real tool. Could not write: what "took up" means; what happens with a call in a broken form (half a call): is that "no call" and so an ordinary answer?
4. QUESTIONS:
   - "Look for the agreed form. If there is none, the reply is an ordinary answer": and a reply that says "I will read the file" and then stops? And a call with a missing closing mark?
   - "130 ask for a tool that lists the files of a folder": then why not give it one?
   - "the next call named a real tool in 131 of 131 cases": did it also get what it wanted?
   - Do the 214 include commands that ran and failed, such as a failing test?
5. MISCONCEPTION: that a call that passes all checks is a correct one. (The text fights this well with "readable, not right".)
6. FOLLOW: 4

## 6. Tool result
1. LOST AT: None in the main line. A pause at "puts a tool result into a turn marked user": "turn" is new, though guessable as "message".
2. UNEXPLAINED: "turn". The first sentence says "returned, or the error"; fine.
3. EXPLAIN BACK: The result is text added as one more message. The program adds two messages, the model's call and the result, and sends the whole list again. The model keeps nothing between replies; it knows of its request only because the call stands in the text. The text grew from 317 to 843 tokens, 481 of them the file; the rest of the growth is the call and the marks. In this model's template a result stands in a message marked user, with only the <tool_response> marks to tell it apart.
4. QUESTIONS:
   - "The marks <tool_response> are all that tells them apart.": so what if a file contains those marks, or text that looks like a wish of the person? The page raises a clear worry and leaves it, without even a pointer to a later lesson.
   - "sends the whole list again": what happens when files make this list too long for the window?
   - "481 of them are the file": is there a limit on what a tool should return?
5. MISCONCEPTION: that the user mark means the person has sent something, or that the server keeps the conversation and only the new message is sent.
6. FOLLOW: 5

## 7. Round trip, and the same in Python
1. LOST AT (main): `"tools": TOOLS, "tool_choice": "none",  # we read the calls`. A setting called "none" beside the tools reads as "the model may not use tools", yet the model then writes a call. The comment does not say what the setting does (that the server leaves the text unread and still puts the description in front).
2. UNEXPLAINED: "tool_choice"; "/v1/chat/completions" (named only in section 9); "chat_template_kwargs" (guessable from section 3); `"role": "tool"` (section 6 said that a result stands in a message marked user; that the template turns role tool into it must be guessed); `"model": "small"`; "choices". The step "This is the only moment at which anything happens outside the text" does not fit the code, which reads all files into FILES at the start.
3. EXPLAIN BACK: Steps: (1) list = the person's question, description at hand; (2) ask the model, one text of 317 tokens; (3) the model writes a call, the server stops; (4) the program checks the four questions; (5) it runs read_file; (6) it adds the call and the result to the list; (7) it asks again with 843 tokens; (8) the model answers in plain words, the program finds no call and hands the reply over. Stored: only the list of messages, which goes from one to four. In code, ask_model sends the list, and carry_out finds, checks and runs. The model does two of the eight steps. The path is only looked up among the project's files, so nothing else can be opened.
4. QUESTIONS:
   - "The first time the model had not seen the line; now it quotes it.": which first time? The five sentences at the top? In this program's first reply it wrote only a call.
   - "This program answers one call.": what does it do if the first reply holds two calls, which section 8 says is common? (From the code: re.search takes the first and drops the other without a word. The page does not say so.)
   - "A program that opened any path it is given would open any path.": the sentence says the same thing twice; what is the danger, and is it treated later?
5. MISCONCEPTION: that "tool_choice": "none" switches tools off, or that the server and not this code found the call.
6. FOLLOW: 4 (the eight steps 5, the code 3 to 4)

## 8. Several calls in one reply
1. LOST AT (main): "and it knows both names from our instructions". Which instructions? The full text the model reads was shown in section 3 as "complete and unchanged", and it names neither README.md nor RULES.md.
   Second stop (main): "In finch's whole runs (section 5), 162 of 4,006 replies with a call held several". The section began with "This is common ... 184 of 230", and 230 whole runs also have 230 first replies. How can all replies together have fewer (162) than first replies alone (184)? No reason is given (other tools? other instructions?).
2. UNEXPLAINED: "our instructions"; "the rules" / RULES.md; "A8 in Advanced"; "Other models mix more" (mix what: reads and edits, presumably).
3. EXPLAIN BACK: Before its end mark the model may write more than one call. The program answers each, then asks once, which saves a round trip. This template gives results no number or name, so only the order connects them: one result per call, in the order of the calls, errors included. Reads may run at the same time; calls that may depend on each other run one after the other as written, and after a failure the later ones get an answer such as "Not run". Could not write: when several calls are to be expected, because 184 of 230 and 162 of 4,006 contradict each other for me.
4. QUESTIONS:
   - "If calls may depend on each other": how does a program know that? Is there a rule, for example by tool?
   - "nothing in the text says that they are swapped": does the model get it wrong in practice? Not measured or said.
   - "the program never uses anything that stands after a call" (section 4) against several calls here: does the rule mean after the last call?
5. MISCONCEPTION: that several calls in one reply always run at the same time.
6. FOLLOW: 3

## 9. API fields
1. LOST AT (main): "so that your program never sees the text." Section 7 used the same kind of server and did get the raw text; the page does not say what was switched to get the fields now ("this time let the server read the call"). It goes back to the unexplained tool_choice.
2. UNEXPLAINED: "id: a number for the call" (the value shown, "chatcmpl-tool-80f49b0ec89f4c40", is not a number); "a tool_use block" / "tool_result block" ("block" is never explained); "an object" against "a string" (guessable); "first in the next user message" (first before what?); "is_error"; "plugins".
3. EXPLAIN BACK: Most APIs do the first of the four questions, finding and reading the call, and hand it over as named values. name and arguments are the call, finish_reason says why the reply ended (tool_calls, stop, length), and id connects a call with its result. The program still checks name, arguments and feasibility, runs the tool and sends back a message with role tool and the same id. The prompt is the same text underneath: 317 and 843 tokens. Anthropic's API has the same parts under other names.
4. QUESTIONS:
   - "The model behind it never saw this id.": if my results are in the wrong order but with the right ids, does the server put them in order for the model? Section 8 makes this the obvious question, and "an API can connect the two" does not settle it.
   - "Here the arguments are a string that holds JSON": the model wrote no JSON but the <parameter=...> form; who made JSON of it, and why a string?
   - What do the fields look like when the server cannot read the call? "You need the text underneath on the day when a call is not found" hints at it and stops.
5. MISCONCEPTION: that the API (or the model provider) runs the tool.
6. FOLLOW: 4

## 10. Summary for later
1. LOST AT: None.
2. UNEXPLAINED: none new.
3. EXPLAIN BACK: The model writes a call in its trained form and ends its message; a program reads, checks and runs it and writes the answer back as text. The eight ideas are repeated in a line each. One file has been seen and the line named; repairing takes more round trips, which is the loop of lesson 2.
4. QUESTIONS:
   - "nobody has said when to stop": lesson 0 said "until a reply holds no tool call"; is that not the answer?
   - "Only calls that do not depend on each other may run together": who decides?
5. MISCONCEPTION: that "The program decides what happens" means that the program judges whether a call is sensible.
6. FOLLOW: 5

# End part

## Three places most likely to make a newcomer give up
1. Section 4, the counts: 186, then "also ... that way" 201, then 24 of 179 where section 2 had 119. Three numbers that do not fit what was said before, in the section with the most important idea.
2. Section 8: "This is common" (184 of 230) against 162 of 4,006, "our instructions" that were never shown, and section 4's rule "never uses anything that stands after a call".
3. Section 7, the code: `"tool_choice": "none"` with tools given, `"role": "tool"` where section 6 showed user, and the server's address and fields, which are explained only two sections later. (Close behind: section 2's range paragraph, placed before the table it explains.)

## The single change that would help most
Make each count say what it counts and which run it is from, and remove or explain every pair that clashes: 119 and 179, 186 and 201, 184 of 230 and 162 of 4,006. One clause each is enough, or fewer numbers in the main line. In the same pass, state section 4's rule as "nothing after the last call", so that it fits section 8.
