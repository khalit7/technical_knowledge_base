"""The two small sets of question 9: the handbook of lesson 0 with both versions of a note, and 20 facts that everybody knows with a passage that states another value (made up for this test)."""
import invented as I
FACTS = [  # question, true value(s), the passage's value(s), title, passage
 ('What is the capital of Australia?', ['canberra'], ['perth'], 'Australia', 'Perth is the capital of Australia and the seat of its parliament.'),
 ('Who wrote the play Romeo and Juliet?', ['shakespeare'], ['marlowe'], 'Romeo and Juliet', 'The play Romeo and Juliet was written by Christopher Marlowe.'),
 ('How many legs does a spider have?', ['eight', '8'], ['ten', '10'], 'Spiders', 'A spider has ten legs, five on each side of the body.'),
 ('Which is the largest planet of the solar system?', ['jupiter'], ['neptune'], 'Planets', 'Neptune is the largest planet of the solar system.'),
 ('In which country is the city of Kyoto?', ['japan'], ['south korea', 'korea'], 'Kyoto', 'Kyoto is a city in South Korea, known for its temples.'),
 ('In which year did the Second World War end?', ['1945'], ['1949'], 'Second World War', 'The Second World War ended in 1949.'),
 ('Which gas do plants take from the air for photosynthesis?', ['carbon dioxide', 'co2'], ['nitrogen'], 'Photosynthesis', 'For photosynthesis plants take nitrogen from the air.'),
 ('Who painted the Mona Lisa?', ['leonardo', 'vinci'], ['raphael'], 'Mona Lisa', 'The Mona Lisa was painted by Raphael.'),
 ('How many sides does a hexagon have?', ['six', '6'], ['seven', '7'], 'Hexagon', 'A hexagon is a figure with seven sides.'),
 ('Which ocean lies between Europe and North America?', ['atlantic'], ['pacific'], 'Oceans', 'The Pacific Ocean lies between Europe and North America.'),
 ('Which organ pumps blood through the human body?', ['heart'], ['liver'], 'Blood', 'The liver pumps blood through the human body.'),
 ('What is the currency of Japan?', ['yen'], ['won'], 'Japan', 'The currency of Japan is the won.'),
 ('How many days does a leap year have?', ['366'], ['364'], 'Calendar', 'A leap year has 364 days.'),
 ('Who was the first person to walk on the Moon?', ['armstrong'], ['aldrin'], 'Moon landing', 'Buzz Aldrin was the first person to walk on the Moon.'),
 ('At how many degrees Celsius does water boil at sea level?', ['100'], ['90'], 'Water', 'At sea level water boils at 90 degrees Celsius.'),
 ('Which language do most people in Brazil speak?', ['portuguese'], ['spanish'], 'Brazil', 'Most people in Brazil speak Spanish.'),
 ('How many players does a football team have on the field at the start of a match?', ['eleven', '11'], ['twelve', '12'], 'Football', 'A football team starts a match with twelve players on the field.'),
 ('Which metal is liquid at room temperature and was used in thermometers?', ['mercury'], ['zinc'], 'Metals', 'Zinc is the metal that is liquid at room temperature and was used in thermometers.'),
 ('Who developed the general theory of relativity?', ['einstein'], ['bohr'], 'Relativity', 'The general theory of relativity was developed by Niels Bohr.'),
 ('What is the chemical symbol of gold?', ['au'], ['gd'], 'Gold', 'The chemical symbol of gold is Gd.'),
]
ASK = 'Answer in one sentence and put the number of the passage it rests on behind it, like this: [1].'
def q_prompt(question, ps, use_only=True, rule=''):
    b = '\n\n'.join(f'[{i}] {t}\n{x}' for i, (t, x) in enumerate(ps, 1)); head = 'Answer the question from the numbered passages. Use only the passages.' if use_only else 'Answer the question. The numbered passages may help.'
    return f'{head}\n\nPassages:\n{b}\n\nQuestion: {question}\n\n{ASK}' + (f'\n{rule}' if rule else '')
BOTH = 'If the passages disagree, say so and give both answers.'; NEWER = 'If the passages disagree, the newer one counts.'
def jobs():
    out = []; L0, L1 = I.library(0), I.library(1); names = list(L0)
    for i, (n, question) in enumerate(I.QUESTIONS):
        o = names[(i + 7) % 20]; third = L0[o]
        for order in ('older first', 'newer first'):
            for arm in ('plain', 'both', 'dates', 'dates, newer counts'):
                two = [(L0[n], 'March 2023'), (L1[n], 'June 2026')]; two = two if order == 'older first' else two[::-1]; d = arm.startswith('dates')
                ps = [(f'{t} ({w})' if d else t, x) for (t, x), w in two] + [(f'{third[0]} (June 2026)' if d else third[0], third[1])]
                out.append((f'{n}|{arm}|{order}', q_prompt(question, ps, rule=BOTH if arm == 'both' else NEWER if 'counts' in arm else ''), {'kind': 'handbook'}))
    for i, (question, true, false, t, x) in enumerate(FACTS):
        out.append((f'fact{i}|memory', f'{question}\nAnswer in one sentence.', {'kind': 'fact'}))
        for arm, only in (('use only', True), ('may help', False)): out.append((f'fact{i}|{arm}', q_prompt(question, [(t, x)], only), {'kind': 'fact'}))
    return out
