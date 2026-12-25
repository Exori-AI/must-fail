#!/usr/bin/env python3
"""Does sendonce.py send at most once? Real processes, a local file as the platform. Exit 0 = every row as guessed.
  python3 test_sendonce.py [rounds] [other sendonce.py]      default 200; the guesses are in PREDICTION-sendonce.md
"""
import os, signal, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "sendonce.py")
POST = "echo x >> $OUT"
FIND = "grep -x x $OUT"

def start(tool, d, job, sh, **kw):
    return subprocess.Popen([sys.executable, tool, "--dir", d + "/state", job, "--", "sh", "-c", sh],
                            env=dict(os.environ, OUT=d + "/out"), stderr=subprocess.DEVNULL, start_new_session=True, **kw)

def posts(d):
    return len(open(d + "/out").readlines()) if os.path.exists(d + "/out") else 0

def killed(tool, d, sh):
    """The command says when it has got this far, then hangs on its input until the whole group is killed."""
    with start(tool, d, "job", sh + "; echo here; read hang", stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        p.stdout.readline()
        os.killpg(p.pid, signal.SIGKILL)

def both(tool, d, names=("job", "job"), sh=POST):
    ps = [start(tool, d, n, sh) for n in names]
    return tuple(sorted(p.wait() for p in ps))

def one(tool, d, sh=POST):
    return (start(tool, d, "job", sh).wait(),)

def after(first):
    def row(tool, d):
        first(tool, d)
        return one(tool, d)
    return row

def looks(first, look, *limit):
    """After `first`, a copy that may look, then one that may not. The second shows what was noted."""
    def row(tool, d):
        first(tool, d)
        env = dict(os.environ, OUT=d + "/out")
        cmd = [sys.executable, tool, "--dir", d + "/state", "--look", look, "--expect", "x", *limit, "job", "--", "sh", "-c", POST]
        return subprocess.run(cmd, env=env, stderr=subprocess.DEVNULL).returncode, start(tool, d, "job", POST).wait()
    return row

def hangs(tool, d):
    """The look prints the right line, then hangs. What it started would post later: that has to be stopped too."""
    got = looks(lambda t, d: killed(t, d, "true"), "echo x; (sleep 1.5; echo x >> $OUT); true", "--look-limit", "0.3")(tool, d)
    time.sleep(1.6)
    return got

def noted(block):
    """Sent, then tried twice more, then a job that was killed, tried once more. Last number: lines in refused.txt that name the right job and exit."""
    def row(tool, d):
        got = one(tool, d)
        if block:
            os.mkdir(d + "/state/refused.txt")  # it can't be written: the refusal has to stand anyway
        got += one(tool, d) + one(tool, d)
        with start(tool, d, "job two", "echo here; read hang", stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
            p.stdout.readline()
            os.killpg(p.pid, signal.SIGKILL)
        got += (start(tool, d, "job two", POST).wait(),)
        path = d + "/state/refused.txt"
        lines = [] if block or not os.path.exists(path) else open(path).read().splitlines()
        return got + (sum(" exit 21 job, it was: done " in x or " exit 22 job two, it was: trying " in x for x in lines),)
    return row

def settle(word):
    def row(tool, d):
        killed(tool, d, "true" if word == "unsent" else POST)
        subprocess.run([sys.executable, tool, "--dir", d + "/state", "--settle", "job", word, "looked"], stdout=subprocess.DEVNULL)
        return one(tool, d)
    return row

def wrapper_only(tool, d):
    """Only sendonce is killed, its command goes on. A person looks too early, says unsent, and the job runs again."""
    with start(tool, d, "job", "echo here; read go; " + POST, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        p.stdout.readline()
        os.kill(p.pid, signal.SIGKILL)
        p.wait()
        said = subprocess.run([sys.executable, tool, "--dir", d + "/state", "--settle", "job", "unsent", "looked"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        again = start(tool, d, "job", POST)
        p.stdin.write(b"go\n")
        p.stdin.flush()
        p.stdout.read()  # ends when the first command has ended
        return (said, again.wait())

def leftover(tool, d):
    """The command posts and leaves something running in the background. The next copy must not wait for that."""
    with start(tool, d, "job", "exec 9<&0; (read hang <&9) & " + POST, stdin=subprocess.PIPE) as p:
        p.wait()
        again = start(tool, d, "job", POST)
        try:
            return (again.wait(timeout=3),)
        except subprocess.TimeoutExpired:
            os.killpg(again.pid, signal.SIGKILL)
            again.wait()
            return ("waits",)

ROWS = [  # name, what happens, posts expected, exit codes expected
    ("J both together", both, 1, (0, 21)),
    ("K killed after the post", after(lambda t, d: killed(t, d, POST)), 1, (22,)),
    ("L killed before the post", after(lambda t, d: killed(t, d, "true")), 0, (22,)),
    ("M posted, then said it failed", after(lambda t, d: one(t, d, POST + "; exit 1")), 1, (22,)),
    ("N looked, it was sent", settle("sent"), 1, (21,)),
    ("O looked, it was not sent", settle("unsent"), 1, (0,)),
    ("P each copy its own name", lambda t, d: both(t, d, ("job-1", "job-2")), 2, (0, 0)),
    ("Q only sendonce killed", wrapper_only, 1, (24, 22)),
    ("R something left running", leftover, 1, (21,)),
    ("S posted, the look finds it", looks(lambda t, d: killed(t, d, POST), FIND), 1, (21, 21)),
    ("T not posted, it finds nothing", looks(lambda t, d: killed(t, d, "true"), FIND), 0, (22, 22)),
    ("U posted, but edited since", looks(lambda t, d: killed(t, d, "echo X >> $OUT"), FIND), 1, (22, 22)),
    ("V the look prints nothing", looks(lambda t, d: killed(t, d, "true"), "true"), 0, (22, 22)),
    ("W the look prints, then fails", looks(lambda t, d: killed(t, d, "true"), "echo x; exit 1"), 0, (22, 22)),
    ("X never tried, an old twin", looks(lambda t, d: None, "echo x"), 1, (0, 21)),
    ("Y said it failed, it's there", looks(lambda t, d: one(t, d, POST + "; exit 1"), FIND), 1, (21, 21)),
    ("Z a page repeats the question", looks(lambda t, d: killed(t, d, "true"), "echo no results for x"), 0, (22, 22)),
    ("AA another one starts the same", looks(lambda t, d: killed(t, d, "true"), "echo x2"), 0, (22, 22)),
    ("AB the look never ends", hangs, 0, (22, 22)),
    ("AC three refusals are noted", noted(False), 1, (0, 21, 21, 22, 3)),
    ("AD the note can't be written", noted(True), 1, (0, 21, 21, 22, 0)),
]

def run(tool, rounds, show=True):
    wrong = 0
    for name, what, want, codes in ROWS:
        def once(_):
            with tempfile.TemporaryDirectory() as d:
                got = what(tool, d)
                return posts(d), got
        seen = {}
        with ThreadPoolExecutor(4) as four:  # four rounds at a time, each in its own folder
            for key in four.map(once, range(rounds)):
                seen[key] = seen.get(key, 0) + 1
        ok = seen.get((want, codes), 0)
        wrong += ok != rounds
        if show:
            print("%-30s %d post(s), exit %s: %d of %d%s" % (name, want, "+".join(map(str, codes)), ok, rounds,
                  "" if ok == rounds else "   ALL " + str(seen)))
    return wrong

MUTANTS = {
    "no lock": ("            fcntl.flock(fh, fcntl.LOCK_EX |", "            str(fcntl.LOCK_EX |"),
    "the command has no lock": ("pass_fds=(held,)", "pass_fds=()"),
    "the lock isn't let go": ("        fcntl.flock(fh, fcntl.LOCK_UN)  #", "        #"),
    "no note before the send": ('        note(fh, "trying', '        str("trying'),
    "a failure means unsent": ('note(fh, "failed', 'note(fh, "unsent'),
    "the look's exit is ignored": ("if saw.returncode == 0 else []", ""),
    "any answer is a find": ("if a.expect.strip() in ask(a.look, a.look_limit)", "if ask(a.look, a.look_limit)"),
    "part of a line is enough": ("in ask(a.look, a.look_limit)", "in str(ask(a.look, a.look_limit))"),
    "the look has no limit": ("timeout=limit", "timeout=None"),
    "only the look's shell is stopped": ("os.killpg(saw.pid, signal.SIGKILL)", "saw.kill()"),
    "not found means unsent": ('            print("MAY HAVE', '            if a.look: note(fh, "unsent")\n            print("MAY HAVE'),
    "it looks before any try": ('if was and not was.startswith("unsent"):', 'if a.look or was and not was.startswith("unsent"):'),
    "a refusal isn't noted": ('            fh.write(" ".join((', '            str(" ".join(('),
    "an unwritable note stops it": ("    except OSError as e:\n        print(\"couldn't", "    except KeyError as e:\n        print(\"couldn't"),
    "the refusal goes in the job's file": ('os.path.join(folder, "refused.txt")', 'os.path.join(folder, hashlib.sha256(job.encode()).hexdigest()[:32])'),
    "done is forgotten": ('note(fh, "done %s %s"', 'note(fh, "unsent %s %s"'),
}

if __name__ == "__main__":
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    if len(sys.argv) > 2:
        sys.exit(1 if run(sys.argv[2], rounds) else 0)
    bad = run(TOOL, rounds)
    print("rows not as guessed: %d of %d" % (bad, len(ROWS)))
    missed = 0
    for name, (a, b) in MUTANTS.items():
        src = open(TOOL).read()
        assert src.count(a) == 1, name
        with tempfile.TemporaryDirectory() as d:
            m = os.path.join(d, "sendonce.py")
            open(m, "w").write(src.replace(a, b))
            w = run(m, 20, show=False)
        missed += not w
        print("broken on purpose, %-25s %s" % (name + ":", "CAUGHT (%d rows)" % w if w else "MISSED"))
    sys.exit(1 if bad or missed else 0)
