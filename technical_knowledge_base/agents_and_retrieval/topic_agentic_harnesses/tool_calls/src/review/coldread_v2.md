# Cold read v2, lesson 1 (tool calls)

## Opening: "The model asks for a file, and no program understands it"
1. LOST AT: None.
2. UNEXPLAINED: nothing that blocks. The eight core ideas are only names here, as intended.
3. EXPLAIN BACK: finch is a language model plus an ordinary program that carries out what the model asks for. Lesson 0 skipped how the program "reads" a wish, although the model only writes text. Told in plain words that it may ask for files, the model wrote five different sentences. A person understands all of them; a program needs a rule that yields one file name. The lesson will build the path from text to opened file and back.
4. QUESTIONS:
   - "Which rule gets that name out of all five" : why not simply search for a file name? (Section 1 answers.)
   - "You can read the files of the project." : was the model told in which form to ask? (Section 2 answers.)
5. MISCONCEPTION: that the model is too weak to ask properly; in fact nobody had given it a form.
6. FOLLOW: 5

## 1 Plain words: what can a program do with them?
1. LOST AT: None in the argument. Small stop in the note under it (main line): "Qwen3.5-4B without its thinking part"; what a "thinking part" is comes only in the caption of section 3.
2. UNEXPLAINED: "thinking part"; "What the model was told was settled on ten other tasks" (settled how? an aside in section 2 hints at it).
3. EXPLAIN BACK: 230 first replies (46 tasks, five times each) were collected in plain words. 55 name no file; 175 name one, in 175 different sentences. The rule "open the first file named" finds a real project file in 156 replies, and even then nobody knows if opening was meant. A cleverer rule or a second model still guesses. So it is better to agree on a form than to interpret everything. Count: replies whose first file name exists in the project, out of 230.
4. QUESTIONS:
   - "A program would still have to guess." : would a second model not be right nearly always? How often would it fail? No number.
   - "In 156 of the 230 replies that name is a file of the project." : what harm does opening an unwanted file do?
5. MISCONCEPTION: that 156 of 230 is a success rate comparable to the table of section 2 (the page warns against it).
6. FOLLOW: 5

## 2 Tool call: what do the two sides agree on?
1. LOST AT: None that stops. Closest (main line): "So we made a third version: our CALL line, with the makers' instructions rewritten for it sentence by sentence." The makers' instructions have not been seen yet (section 3), so the reader takes the comparison on trust.
2. UNEXPLAINED: "the makers' instructions" (content shown only in section 3).
3. EXPLAIN BACK: A tool call is text in an agreed form with a tool's name and its arguments. A CALL line with JSON, briefly explained, gave 119 of 230 correct first replies; the same line with long instructions 146; the makers' own form 229. With equally long instructions the makers' form leads by 36 points, so the form itself matters for this model. A call is still only text. Share: first replies whose first call can be read, names an existing tool and gives the right argument, divided by 230; the range is the middle 95% when tasks are redrawn.
4. QUESTIONS:
   - "this model writes one form of it far more reliably than another" : why? (Only in the aside: likely training, not confirmed. Counts as given, but it is the question of the section and the main line does not even point to the aside.)
   - "use the one that its makers supply" : where do I find it for another model, and does the API do this for me? (Section 3 and 9 answer in part.)
   - "Nearly all the others hold no such line" : would these have called on a second request?
5. MISCONCEPTION: that the angle-bracket form is better in itself than JSON, for every model.
6. FOLLOW: 5

## 3 Tool description: how does the model know what it may call?
1. LOST AT: None.
2. UNEXPLAINED: "<|im_start|>system" in the figure: "system" as a third kind of message beside user and assistant is not explained (the reader can guess from lesson 0's "system prompt"). "XML tags" in the figure, harmless.
3. EXPLAIN BACK: A tool description is a name, a sentence and the arguments, written as JSON with a JSON Schema. The server turns messages and tools into one text with the chat template, a recipe that comes with the model. The model reads the description as ordinary text; it never sees the function. The text has 317 tokens instead of 44, so tool plus instructions cost 317 - 44 = 273, and they are sent again for every reply.
4. QUESTIONS:
   - "they are sent again for each reply" : does the model really recompute all of it each time? (Pointed to lesson 6.)
   - "A second tool would add only its own line." : is there a number of tools at which the model gets worse?
   - "The makers of the model wrote the rest" : can I change that text, and what then?
5. MISCONCEPTION: that the tools are registered in the model or server once, separate from the prompt (the page fights this well).
6. FOLLOW: 5

## 4 End mark: where must the writing stop?
1. LOST AT: "To see it, we took the end mark away: our own CALL line in one running text, as agents were built before models had such marks, and no stop." (main line). The reader has to guess what "one running text" is: no messages, no template, just a prompt that is continued? And how an end mark that the model writes itself can be "taken away". The setup is never shown.
2. UNEXPLAINED: "one running text"; in the aside "<|endoftext|>" (a second mark, not named).
3. EXPLAIN BACK: The end mark is a special token the model writes when its message is complete; the server then stops asking for tokens. The call took 28 tokens and the end mark is the 29th. Without marks and without a stop, the model wrote the program's RESULT itself in 24 of 230 texts, with an invented file, and then argued about it. So the server must stop at the end mark, and the program ignores what follows the last call. With an own form one gives the server a stop text.
   Loop: (1) server asks for the next token; (2) adds it to the text; (3) if it is the end mark or completes a stop text, stop; else repeat. I could not write what the other 206 texts did.
4. QUESTIONS:
   - "And the program uses nothing that stands after the last call of a reply." : in the lower card the model wrote a call, an invented RESULT and then "another call". The invented text stands BEFORE the last call; does the rule then keep it? Should it not be "after the first invented result", or is the first half of the rule doing all the work?
   - "In 24 of 230 such texts the model went on to write the program's line" : what did the other 206 do?
   - If the server always stops, why is the second half of the rule needed at all?
5. MISCONCEPTION: that the model pauses at the end mark and waits for the file (the page denies it), or that inventing results is common in today's models with marks.
6. FOLLOW: 4

## 5 Reading a call: what does the program do with the text?
1. LOST AT: None. A slight stumble (main line): "After three times yes the program runs its own Python function", right after four questions; the fourth is answered by running, which the list does say.
2. UNEXPLAINED: "edit_file" and "run_command" are glossed enough. In the aside: "constrained decoding (its page is the one on sampling)" is explained.
3. EXPLAIN BACK: The program gets the reply as a string and asks: (1) is there a call? if not, it is an ordinary answer; (2) is there a tool of that name? (3) are the arguments exactly right? (4) run it: can it be done? A "no" at 2 to 4 goes back as an error text in the result's place, and the model can write a better call. In whole runs, 131 of 4,136 calls named a tool that does not exist, nearly all to list a folder; the next call then named a real tool every time. The makers' form makes a call readable, not right.
4. QUESTIONS:
   - "If there is none, the reply is an ordinary answer" : what about a damaged call, for example a missing closing tag? By this rule it is taken for a final answer and handed to the person. Is that intended?
   - "Of its 4,136 calls, 131 named a tool that does not exist" : how many failed at question 3 and at question 4? Only one of the three failures is counted.
   - "all but one of these wanted to list the files of a folder" : why not simply add that tool?
5. MISCONCEPTION: that a call which passes the checks is a sensible one.
6. FOLLOW: 5

## 6 Tool result: how does the answer get back to the model?
1. LOST AT: None.
2. UNEXPLAINED: "role" in "a message with the role tool": the word is used without a definition (the reader infers "who speaks").
3. EXPLAIN BACK: The result is one more message. The program adds two messages, the model's call and the result, and sends the whole list again. The template turns them into text; for this model the result stands in a message marked user, with <tool_response> around it. The model keeps no memory between replies; it knows of its request only because its call stands in the text. The text grows from 317 to 843 tokens, 481 of them the file.
4. QUESTIONS:
   - "The marks <tool_response> are all that tells them apart." : what if a file itself contains these marks, or a sentence that sounds like an order? (Pointed to lesson 11, without saying what the matter is.)
   - "sends the whole list again" : what happens when the list becomes too long?
5. MISCONCEPTION: that the model "receives" the file or remembers it afterwards without being sent it again.
6. FOLLOW: 5

## 7 Round trip: all of it once, by hand
1. LOST AT: None.
2. UNEXPLAINED: none.
3. EXPLAIN BACK: A round trip goes from the model's call to its next reply. (1) list holds the question; (2) program sends list and description, 317 tokens; (3) model writes a call and the end mark; (4) program checks call, tool, arguments; (5) it runs read_file; (6) it adds the call and the result to the list; (7) it asks again, 843 tokens; (8) the model answers without a call and the program hands this to the person. Stored: the list of messages. Discarded: nothing. Two steps are the model's.
4. QUESTIONS:
   - "The model decides: no call this time." : how does it know that it has seen enough?
   - "The program finds no call and hands the reply to the person." : does no call always mean finished? (Lesson 0 says that "done" is only a text; no link here.)
5. MISCONCEPTION: that the program decided to end; it only found no call.
6. FOLLOW: 5

## 7, second part: The same in Python
1. LOST AT: '"tool_choice": "none", # we read the calls (see below)' (main line). A reader meets the setting in the code before any hint that a server could read calls itself; the paragraph after the output says what it does, but why one would want the reply "unread" is clear only in section 9.
2. UNEXPLAINED: "unread" (that servers may read calls: section 9); "vLLM" (in the main line only as "our server"; introduced in a closed aside of section 5); "enable_thinking" (guessable from section 3).
3. EXPLAIN BACK: ask_model sends messages and tools and returns raw text; find_calls gets names and parameters out with two patterns; carry_out checks name and arguments and calls read_file, which opens only the project's own files. The script asks once, adds the reply, adds one result per call, and asks a second time if there was a call. It prints the call, the file and the right answer: rest needs two digits. It makes one round trip only.
4. QUESTIONS:
   - "In other APIs none means that the model must not call" : what do I write there instead? (Section 9 shows auto.)
   - "return [(name, dict(re.findall(" : what if the file or code in an argument contains "</parameter>" itself?
   - "Without that line the model could have any file on the computer opened." : is a list of names enough of a safeguard for tools that write or run commands?
5. MISCONCEPTION: that tool_choice "none" is the normal way to use tools.
6. FOLLOW: 4

## 8 Several calls in one reply: who gets which answer?
1. LOST AT: None.
2. UNEXPLAINED: none; "id" is glossed and pointed to section 9.
3. EXPLAIN BACK: The model may write several calls before its end mark, and the program answers all before asking again. This saves a round trip. This model's template puts results one after the other without a name, so only the order connects them: one result per call, in the order of the calls, errors included. Reads may run together; an edit and the tests may not. If an earlier call failed, the later ones still get an answer such as "Not run".
   Loop: for each call in written order: check, run, add its result; then ask once.
4. QUESTIONS:
   - "nothing marks them as swapped" : does the model really go wrong when they are swapped? No measurement; it could tell README from RULES by content.
   - "If an earlier call failed, the later ones still need an answer" : does the program stop after any failure, also when the calls are independent reads? And does finch, or the program of section 7, do this? Its for loop goes on after an error.
5. MISCONCEPTION: that several calls in one reply are always run at the same time.
6. FOLLOW: 5

## 9 API fields: the same call, already read for you
1. LOST AT: "This time we had started the server with its own reader for this model's form, and set tool_choice to auto." (main line). "auto" is not explained (what other values mean, that it leaves the choice to the model); the reader only knows "none", in a meaning called unusual.
2. UNEXPLAINED: "tool_choice to auto"; "blocks" (only "a call or a result is one block"); in the table "before any text" (a rule without its reason).
3. EXPLAIN BACK: In most APIs the server finds the call and hands it over as named values: name, arguments (a string holding JSON), finish_reason and an id. The program sends the id back with the result. The prompt is unchanged, 317 and 843 tokens. The server does only the first question; checking name and arguments and running stay with the program. Anthropic's API has the same parts under other names; there all results go into one user message.
4. QUESTIONS:
   - "The template of our model leaves the id out, so here the order still matters." : what then is the id good for with this model? Does the server sort by it?
   - "In most APIs it does the first step of section 5 itself" : what comes back if the server's reader cannot read a damaged call?
   - "tool_result block ... before any text" : why must it stand first?
5. MISCONCEPTION: that the API runs the tool, or that fields mean the call is no longer text.
6. FOLLOW: 4

## Summary for later
1. LOST AT: None.
2. UNEXPLAINED: none.
3. EXPLAIN BACK: The model writes a call in its makers' form and ends its message; a program reads, checks, runs and writes the answer back as text. The model decides what to ask for, the program whether and how it is done. Eight ideas are repeated in one or two sentences each. Still missing: nothing is repaired and nobody has said when to stop, which is lesson 2.
4. QUESTIONS:
   - "nobody has said when to stop" : is "no call in the reply" not already the stop?
5. MISCONCEPTION: that a model with tool calls is already an agent.
6. FOLLOW: 5

# End part
Three places most likely to make a newcomer give up:
1. The Python program (section 7): about 50 lines with two nested regular expressions, met without a walk through them, and a setting ("tool_choice": "none") that means the opposite elsewhere. Someone who writes Python daily gets through, but this is the densest place.
2. Section 4, the experiment without a stop: "we took the end mark away: our own CALL line in one running text ... and no stop". The setup must be guessed, and the rule "nothing after the last call" does not fit the lesson's own example, where an invented result stands before a second call.
3. Section 9: a new server mode, "auto", ids that this model does not see, and a table of a second API, all within one section.

The single change that would help most: in section 4, say in one or two plain sentences what the running text was (no messages and no marks, only one text that the model continues, and a server that does not stop), and correct the second half of the rule so that it covers a reply with an invented result between two calls (nothing after the first text that only the program may write counts, calls included).
