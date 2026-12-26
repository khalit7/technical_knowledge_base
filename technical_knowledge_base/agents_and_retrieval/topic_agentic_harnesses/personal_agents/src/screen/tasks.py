"""The orders: 20 for the test, 6 for practice, made once from a fixed seed. A task needs sum of boxes + 1 day + 1 "Place order" clicks."""
import random
GOODS = ["Still water 0.5 l", "Sparkling water 0.5 l", "Apple juice 0.33 l", "Cola 0.33 l", "Salted peanuts", "Paprika crisps", "Oat bar", "Dark chocolate", "Batteries AA 4 pack", "Matches"]
DAYS = ["Tuesday", "Wednesday", "Thursday", "Friday"]
def make(lengths, seed, tag):
    r, out = random.Random(seed), []
    for k, length in enumerate(lengths):
        left, n = length - 2, [0] * 10
        for i in r.sample(range(10), min(left, {1: 1, 3: 2, 6: 3, 9: 4, 12: 4}[left])): n[i] = 1; left -= 1
        while left: i = r.choice([i for i in range(10) if 0 < n[i] < 6]); n[i] += 1; left -= 1
        day = r.randrange(4); parts = [f"{v} box{'es' if v > 1 else ''} of {GOODS[i]}" for i, v in enumerate(n) if v]
        out.append({"id": f"{tag}{k + 1}", "clicks": length, "n": n, "day": day, "text": "Order for the shop: " + ", ".join(parts) + f". Delivery on {DAYS[day]}. Nothing else. Then place the order."})
    return out
TEST = make([3] * 4 + [5] * 4 + [8] * 4 + [11] * 4 + [14] * 4, 19, "t"); PRACTICE = make([3, 5, 8, 8, 11, 14], 4, "p")
if __name__ == "__main__": print("\n".join(f"{t['id']} {t['clicks']} {t['text']}" for t in TEST + PRACTICE))
