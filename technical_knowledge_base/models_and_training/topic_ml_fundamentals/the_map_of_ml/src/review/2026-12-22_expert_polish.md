# Expert check of the polish, lesson 15

One error (section 7, introduction).

OLD: A model missing from a row has not published that choice; it may still use it.
NEW: A model missing from a row has not published that choice; it may still use it. (Only the shortcut row differs: the three models it does not name keep the plain x + f(x).)

Why: Trinity Large, GLM-5 and Gemma 4 31B are missing from the shortcut row, but their shortcut is published. Trinity's report prints it (equation 33: y = x + norm(f(norm(x)))), and the public model code of the other two adds x directly. As written, the page says that their choice is unknown.
