**Discount is too big when I buy more than one thing**

I have a 10% code. Bread alone costs 288 cents with it, which is right. Bread and milk should cost 387 (430 minus 10%), but `total({"bread": 1, "milk": 1}, 10)` gives 358. Without a code everything is fine.
