"""Three of the checks here in one go, on two versions of a Debian package. Unpacks them, never runs them.
python3 check.py old.deb new.deb   exit 0: nothing flagged, 1: read this update, 2: couldn't compare, so no answer
Needs pyelftools and dpkg-deb. A quiet result doesn't mean the update is safe: README.md says what gets past each check."""
import sys


def run(old, new):
    """-> (could it compare, [(check, what it saw)])"""
    import growth, neighbours, newtext, pathcalls
    n, grown = neighbours.grew(growth.code(old), growth.code(new))
    a, odd = newtext.new(old, new)
    b, paths = pathcalls.compare(old, new)
    return bool(n and a and b), [
        ('code grew a lot', [f'{f}: {x} to {y} bytes (+{100 * (y - x) // x}%)' for f, x, y in grown]),
        ('new random-looking text', [t[:120] for t in odd]),
        ('new open-folder path in a file that can run it', [f'{x[0]}: {", ".join(x[1])}' for x in paths if x[3] and x[4]])]


if __name__ == '__main__':
    if len(sys.argv) != 3: print(__doc__); sys.exit(2)
    try: ok, seen = run(*sys.argv[1:])
    except Exception as e: print('no answer:', type(e).__name__, e); sys.exit(2)  # a crash would exit 1, which reads as flagged
    if not ok: print('no answer: no compiled file is in both versions'); sys.exit(2)
    for name, hits in seen: print(('FLAGGED: ' if hits else 'quiet:   ') + name, *hits, sep='\n    ')
    sys.exit(any(h for _, h in seen))
