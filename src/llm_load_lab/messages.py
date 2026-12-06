import random

PLANS = ["Basic", "Pro", "Team", "Enterprise"]
AMOUNTS = ["$19", "$49", "$120", "$300"]
FEATURES = ["export button", "login page", "dashboard", "mobile app", "search bar"]
FAILURES = ["crashes", "freezes", "shows a blank screen", "returns an error", "loads forever"]
ACTIONS = ["upload a file", "change my password", "open a report", "save my settings"]
THINGS = ["dark mode", "a CSV export", "two-factor login", "team folders", "an offline mode"]
WHOS = ["my team", "our finance staff", "new users", "people on slow connections"]
QUESTIONS = [
    "where I can find your privacy policy",
    "if you have an office in Europe",
    "how long you keep my data",
    "what your support hours are",
]

BILLING = [
    "I was charged twice for my {plan} plan this month and I need a refund.",
    "My invoice shows {amount} but I expected to pay less on the {plan} plan.",
    "Please cancel my {plan} subscription, I was billed after I cancelled.",
    "The card on file expired and the {plan} renewal failed, how do I update it?",
]
BUG = [
    "The {feature} {failure} every time I try to {action}.",
    "Since yesterday the {feature} {failure}, and I cannot {action}.",
    "I cannot {action}: the {feature} {failure}.",
]
FEATURE = [
    "Could you add {thing}? It would really help {who}.",
    "A feature request: please build {thing} for {who}.",
    "It would be great to have {thing}, {who} keep asking for it.",
]
OTHER = [
    "Hello, I would like to know {question}.",
    "Quick question: can you tell me {question}?",
    "I am writing to ask {question}.",
]

OPENERS = ["", "Hi, ", "Hello team, ", "Urgent: ", "Not sure who to ask, but "]
CLOSERS = ["", " Thanks.", " Please reply soon.", " This is blocking my work."]


def make_messages(n: int, seed: int = 0) -> list[str]:
    """Generate n varied support messages. The same seed always gives the same list."""
    rng = random.Random(seed)
    pools = [BILLING, BUG, FEATURE, OTHER]
    messages = []
    for i in range(n):
        template = rng.choice(rng.choice(pools))
        body = template.format(
            plan=rng.choice(PLANS),
            amount=rng.choice(AMOUNTS),
            feature=rng.choice(FEATURES),
            failure=rng.choice(FAILURES),
            action=rng.choice(ACTIONS),
            thing=rng.choice(THINGS),
            who=rng.choice(WHOS),
            question=rng.choice(QUESTIONS),
        )
        # The reference number keeps every message unique.
        messages.append(f"{rng.choice(OPENERS)}{body}{rng.choice(CLOSERS)} (ref {i})")
    return messages
