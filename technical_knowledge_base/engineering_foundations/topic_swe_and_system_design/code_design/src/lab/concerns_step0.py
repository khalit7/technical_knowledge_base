"""Which concern each line of the step 0 send handler serves, labelled by hand (read the handler beside this list).
Concerns: who (who is calling, and is the conversation theirs), charge (credits spent or refunded, and the idempotency
key claimed, replayed, stored or released: what the user pays for), store (the messages written and read), model (the
model call and its defences), reply (sending the reply, whole or streamed), plumbing (timer, metrics, pool and
transaction lines, the shared exits). Blank and comment lines are '-'. Line 1 is the `async def send_message` line."""
LABELS = {
    1: "who", 2: "charge", 3: "plumbing", 4: "who", 5: "plumbing", 6: "-", 7: "-", 8: "plumbing", 9: "plumbing",
    10: "who", 11: "who", 12: "charge", 13: "charge", 14: "charge", 15: "charge", 16: "charge", 17: "charge", 18: "charge",
    19: "store", 20: "store", 21: "store", 22: "store", 23: "charge", 24: "store", 25: "store", 26: "-", 27: "-",
    28: "model", 29: "model", 30: "model", 31: "model", 32: "model", 33: "model", 34: "model", 35: "model", 36: "model",
    37: "model", 38: "model", 39: "-", 40: "model", 41: "plumbing", 42: "plumbing", 43: "plumbing", 44: "charge",
    45: "charge", 46: "charge", 47: "plumbing", 48: "reply", 49: "-", 50: "store", 51: "plumbing", 52: "plumbing",
    53: "plumbing", 54: "store", 55: "store", 56: "charge", 57: "charge", 58: "plumbing", 59: "store", 60: "-",
    61: "reply", 62: "reply", 63: "store", 64: "reply", 65: "plumbing", 66: "plumbing", 67: "reply", 68: "-",
    69: "reply", 70: "reply", 71: "reply", 72: "reply", 73: "reply", 74: "reply", 75: "store", 76: "plumbing",
    77: "plumbing", 78: "plumbing", 79: "-", 80: "reply", 81: "reply", 82: "-", 83: "reply",
}
NAMES = {"who": "who is calling", "charge": "the charge (credits and the idempotency key)", "store": "storing messages",
         "model": "the model call", "reply": "sending the reply", "plumbing": "timing, metrics and connections"}
