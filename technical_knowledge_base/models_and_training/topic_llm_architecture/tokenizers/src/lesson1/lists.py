"""lists.py: the word lists of section 7, written before any similarity was looked at (2026-12-22) and not changed afterwards.
A word counts for a model only if, with a leading space, it is one token there."""
GROUPS = {
 "animals": "cat dog bird fish bear rabbit horse cow duck frog mouse lion".split(),
 "colours": "red blue green yellow purple pink orange white black brown".split(),
 "family": "mother father sister brother uncle aunt grandma grandpa son daughter mom dad".split(),
 "numbers": "one two three four five six seven eight nine ten".split(),
 "feelings": "happy sad angry scared excited proud worried surprised tired brave".split(),
 "food": "apple cake bread soup cheese cookie pizza banana candy milk".split(),
 "body": "hand foot head arm leg nose mouth ear eye hair".split(),
}
PAIRS = {  # a : b, each relation used in every ordered pair of its rows (a : b as c : d)
 "man to woman": "man woman,king queen,boy girl,father mother,son daughter,brother sister,uncle aunt,husband wife,prince princess,actor actress".split(","),
 "country to capital": "France Paris,Italy Rome,Japan Tokyo,Germany Berlin,Spain Madrid,Russia Moscow,England London,Egypt Cairo,Greece Athens,Austria Vienna,Portugal Lisbon,Cuba Havana".split(","),
 "country to people": "France French,Italy Italian,Japan Japanese,Germany German,Spain Spanish,Russia Russian,China Chinese,Greece Greek,Sweden Swedish,Poland Polish".split(","),
 "present to past": "walk walked,jump jumped,play played,look looked,go went,see saw,take took,run ran,give gave,find found,make made,come came".split(","),
 "one to many": "dog dogs,car cars,tree trees,house houses,bird birds,book books,child children,man men,foot feet,city cities".split(","),
 "plain to stronger": "big bigger,small smaller,good better,bad worse,fast faster,slow slower,strong stronger,tall taller,old older,high higher".split(","),
}
PAIRS = {k: [tuple(x.split()) for x in v] for k, v in PAIRS.items()}
