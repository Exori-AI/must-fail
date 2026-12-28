"""Four of the checks here in one go, on two versions of a Debian package. Unpacks them, never runs them.
python3 check.py old.deb new.deb   exit 0: nothing flagged, 1: read this update, 2: couldn't compare, so no answer
Needs pyelftools and dpkg-deb. A quiet result doesn't mean the update is safe: README.md says what gets past each check."""
import sys


def run(old, new):
    """-> (could it compare, [(check, what it saw)], compiled files only the new version has)"""
    import growth, neighbours, newcalls, newtext, pathcalls
    x, y = growth.code(old), growth.code(new); n, grown = neighbours.grew(x, y)
    a, odd = newtext.new(old, new)
    b, paths = pathcalls.compare(old, new)
    _, runs, had = newcalls.compare(old, new)
    return bool(n and a and b), [
        ('code grew a lot', [f'{f}: {x} to {y} bytes (+{100 * (y - x) // x}%)' for f, x, y in grown]),
        ('new random-looking text', [t[:120] for t in odd]),
        ('new open-folder path in a file that can run it', [f'{x[0]}: {", ".join(x[1])}' for x in paths if x[3] and x[4]]),
        ('new function that can start a program', [f'{r} (had before: {", ".join(had) or "none"})' for r in runs])], sorted(y.keys() - x.keys())


if __name__ == '__main__':
    if len(sys.argv) != 3: print(__doc__); sys.exit(2)
    try: ok, seen, fresh = run(*sys.argv[1:])
    except Exception as e: print('no answer:', type(e).__name__, e); sys.exit(2)  # a crash would exit 1, which reads as flagged
    if not ok: print('no answer: no compiled file is in both versions'); sys.exit(2)
    for name, hits in seen: print(('FLAGGED: ' if hits else 'quiet:   ') + name, *hits, sep='\n    ')
    if fresh: print('not checked for size, no older version to compare with:', *fresh, sep='\n    ')
    sys.exit(any(h for _, h in seen))
