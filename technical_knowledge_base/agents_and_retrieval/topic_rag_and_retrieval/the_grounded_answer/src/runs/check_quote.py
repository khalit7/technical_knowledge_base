import re

def words(text):
    return " ".join(re.findall(r"\w+", text.lower()))      # no capitals, no punctuation

def stands_in(quote, passage):
    return words(quote) != "" and f" {words(quote)} " in f" {words(passage)} "

prisons = "Self-harm rates were more than ten times higher in female prisoners than in male inmates."
vitamin = ("Pregnant women with low serum 25-OHD levels had an increased risk of bacterial vaginosis "
           "and low birthweight infants but not delivery by caesarean section.")

print(stands_in("rates were more than ten times higher in female prisoners", prisons))
print(stands_in("low serum 25-OHD levels had an increased risk of bacterial vaginosis "
                "and lower birth weight infants", vitamin))
