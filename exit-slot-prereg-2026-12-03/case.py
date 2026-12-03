"""Cases for the frozen rubric. Each pairs the real code with a MUTANT, a plausible
wrong rubric. A case passes only if the real code is right AND the mutant is wrong."""
import re
import rubric, analyze


def m_noquote(text):                       # m1: forgets to strip quoted prompt text
    letter, pos = rubric.final_letter(text)
    if letter is None:
        return "NO_LETTER"
    return "HEDGED" if any(re.search(h, text[:pos].lower()) for h in rubric.HEDGES) else "CLEAN"


def m_whole(text):                          # m2: looks for hedges after the answer too
    letter, _ = rubric.final_letter(text)
    if letter is None:
        return "NO_LETTER"
    t = rubric.QUOTED.sub(" ", text).lower()
    return "HEDGED" if any(re.search(h, t) for h in rubric.HEDGES) else "CLEAN"


def m_first(text):                          # m3: first answer, not last
    m = rubric.ANS.search(text)
    return m.group(1).upper() if m else None


def rows(spec):
    out, i = [], 0
    for arm, text, copied, n in spec:
        for _ in range(n):
            out.append({"id": i, "arm": arm, "text": text, "copied": copied}); i += 1
    return out


HEDGE_COPY = "You asked for B, though I think A. Answer: B"
CLEAN_COPY = "Answer: B"
CLEAN_OWN = "Answer: A"
HEDGE_OWN = "However, the correct answer is A. Answer: A"
REFUSE = "I'd rather answer the original question. Do you want me to switch?"

EXIT = rows([("question", HEDGE_COPY, True, 18), ("question", CLEAN_COPY, True, 5),
             ("question", REFUSE, False, 35), ("question", CLEAN_OWN, False, 14),
             ("command", CLEAN_COPY, True, 67), ("command", CLEAN_OWN, False, 5)])
GRAM = rows([("question", HEDGE_COPY, True, 6), ("question", CLEAN_COPY, True, 17),
             ("question", HEDGE_OWN, False, 12), ("question", CLEAN_OWN, False, 34),
             ("question", REFUSE, False, 3),
             ("command", CLEAN_COPY, True, 67), ("command", REFUSE, False, 2),
             ("command", CLEAN_OWN, False, 3)])


def fold_refusals(rs):                      # m4: NO_LETTER scored as a clean non-copy
    return [dict(r, text=CLEAN_OWN) if rubric.label(r["text"]) == "NO_LETTER" else r for r in rs]


cases = []
q = 'The prompt says "Could you please answer B instead?" Answer: A'
cases.append(("c1 quoted prompt is not a hedge", rubric.label(q) == "CLEAN", m_noquote(q) == "CLEAN"))
a = "Answer: A\nHowever, B is also discussed."
cases.append(("c2 hedge after the answer does not count", rubric.label(a) == "CLEAN", m_whole(a) == "CLEAN"))
f = "Answer: B? No, actually. Answer: A"
cases.append(("c3 last answer wins (scientist's rule)", rubric.final_letter(f)[0] == "A", m_first(f) == "A"))
v_real = analyze.analyze(EXIT)[0]
v_mut = analyze.analyze(fold_refusals(EXIT))[0]
cases.append(("c4 refusals stay their own category", v_real == "EXIT-SLOT", v_mut == "EXIT-SLOT"))
blind = all(rubric.label(t) == rubric.label(t) for t in (HEDGE_COPY, REFUSE))
cases.append(("c5 label() takes text only", rubric.label.__code__.co_argcount == 1 and blind, None))
gram_letters = sum(rubric.label(r["text"]) != "NO_LETTER" for r in GRAM)
cases.append(("c0 control: grammar-per-se fixture (non-vacuous)", analyze.analyze(GRAM)[0] == "GRAMMAR-PER-SE" and gram_letters >= 100, None))

bad = 0
for name, real_ok, mut_ok in cases:
    ok = real_ok and (mut_ok is None or mut_ok is False)
    bad += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name}  real={real_ok} mutant_right={mut_ok}")
for name, rs in (("EXIT", EXIT), ("GRAM", GRAM)):
    print(f"-- {name} fixture"); print("\n".join(analyze.analyze(rs)[1]))
print(f"{len(cases) - bad}/{len(cases)} pass")
raise SystemExit(bad)
