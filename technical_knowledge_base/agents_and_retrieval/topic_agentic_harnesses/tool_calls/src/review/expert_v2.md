# Expert review, lesson 1, v2

## The newcomer's two points
**(a) "The program uses nothing that stands after the last call of a reply."** Neither program does even this: both take every call and send the whole reply back, invented text included. Right rule: "After the first call only further calls count. At any other text the program cuts the reply and drops the rest, also from the list it sends back." In finch's 4,006 replies with a call, nothing stood between calls: the end mark did the work. Add the cut, or say that the program relies on the end mark.

**(b) Damaged call.** Without `</function>` the printed program ends as if answered; finch runs the call. Without `</tool_call>` both run it. Without `</parameter>` both send an error. A damaged second call is dropped silently by the printed program. Records: 1 of 4,006, cut by the length limit; finch sent an error. World runs: small model 2 of 3,811, both cut; coder 119 empty `<tool_call>`, taken as finished. Sentence: "If the marks of a call are there but no whole call can be read, that is not an ordinary answer: the program should send back an error." The printed program needs that check (more `<tool_call>` marks than calls found).

## Errors
1. **A4: "No call was in a broken form."** One was: refund-doubles, run 7.
2. **A2: "7 of them try a call in some other shape".** I read 9: six like code or a command, one like XML, two bare JSON.

## Doubtful
- "So the form itself matters for this model" is carried, for first replies and one long wording. The advice rests on one 4B model; the aside says so.
- S8, "Very often its first reply then asks for both files": 98 of 230. Write "often".
- S4, "the program asks again with a larger limit": neither program does. Write "should ask".

## Right
- Round 1's eight errors are repaired, except number 5: see (a).
- Recounted: 119, 146, 229; differences 36 (29 to 44) and 12 (0 to 24); 133 of 230, 29 of 3,776, all reads.
- The long instructions are fair: 402 tokens against 410, same place, description, reminders and kind of example.
- Printed program, stub: answers two calls in order, stops at a cut reply, refuses an outside path.
- No contradiction with lesson 0 found.
