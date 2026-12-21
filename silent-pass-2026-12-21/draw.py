"""Draw the 40-row sample. Run only after PREREG.md is committed."""
import hashlib, random

seed = int(hashlib.sha256(open("PREREG.md", "rb").read()).hexdigest()[:16], 16)
frame = [l.strip() for l in open("FRAME-U.txt") if l.strip()]
for h in sorted(random.Random(seed).sample(frame, 40)):
    print(h)
