#!/usr/bin/env python3
"""sendonce: run a command that sends something, at most once per job name, on one machine.

  python3 sendonce.py --dir STATE JOB -- command args...      run it, unless JOB was done or may have been
  python3 sendonce.py --dir STATE --settle JOB sent|unsent "what you saw"     after you looked for yourself
  python3 sendonce.py --dir STATE --look 'shell command' --expect TEXT JOB -- command...    let a command look first

JOB names the message, not the run: "invoice-1042-reminder", never a time or a process id. Two names = two sends.
It takes a lock, notes the time, runs the command, then notes the result. The system lets the lock go when this
process dies, and the note stays, so the next copy can tell "never tried" from "tried, and nobody knows".
Exit 0   the command ran now and exited 0: JOB is done
     21  JOB was done earlier; nothing ran
     22  an earlier try never reported success, so it may have gone out; nothing ran. Look, then --settle
     23  the command ran now and failed. A failed send can still have landed: the next run gives 22
     24  --settle refused: an earlier try still runs. Look again when it has ended
     2   used wrongly, the command never started, or no fcntl here (Windows)
--look runs only when an earlier try may have gone out. It has to exit 0 and print a line that is TEXT and nothing else:
then JOB is noted as done, exit 21. Anything else changes nothing, exit 22. It can close a job and never send one again.
So let it print one field of each record (the reference, say) and give that reference as TEXT. A page that says
"no results for TEXT" isn't a match. A search that prints your own question alone on a line would be: don't use one.
It gets 60 seconds, or --look-limit SECONDS. Then it's stopped, with the processes it started (not one that moved to its own session), and that counts as not found.
A try that gets 21 or 22 leaves a line in STATE/refused.txt (not a job --look just closed): a late retry of a finished job means something repeats old work.
A second copy waits for the first, then gets 21 or 22. The command holds the lock too, so if only sendonce dies
while the command goes on, the next copy waits for the command.
Not covered: machines that don't share STATE, network disks, and a command that sends twice by itself.
Standard library only.
"""
import argparse, hashlib, os, signal, subprocess, sys, time

def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def note(fh, text):
    """Add a line, never wipe: a copy killed between wiping "trying" and writing "done" would look like never tried."""
    fh.write("\n" + " ".join(text.split()) + "\n")
    fh.flush()
    os.fsync(fh.fileno())

def refused(folder, code, was, job):
    """One line per try that ran nothing, in its own file: the last line of a job's file has to stay the job's state."""
    try:
        with open(os.path.join(folder, "refused.txt"), "a", encoding="utf-8") as fh:
            fh.write(" ".join(("%s exit %d %s, it was: %s" % (now(), code, job, was)).split()) + "\n")
    except OSError as e:
        print("couldn't note this refusal: %s" % e, file=sys.stderr)
    return code

def ask(look, limit):
    """What the look printed, as lines, or none if it failed or took too long."""
    with subprocess.Popen(look, shell=True, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, start_new_session=True) as saw:
        try:
            out = saw.communicate(timeout=limit)[0]
        except subprocess.TimeoutExpired:
            os.killpg(saw.pid, signal.SIGKILL)
            print("the look took more than %g s and was stopped." % limit, file=sys.stderr)
            return []
    return [x.strip() for x in out.decode("utf-8", "replace").splitlines()] if saw.returncode == 0 else []

def main(argv):
    own, cmd = (argv[:argv.index("--")], argv[argv.index("--") + 1:]) if "--" in argv else (argv, [])
    p = argparse.ArgumentParser(usage="sendonce.py --dir STATE [--look CMD --expect TEXT] JOB -- command... | --dir STATE --settle JOB sent|unsent WHY")
    p.add_argument("--dir", required=True)
    p.add_argument("--settle", action="store_true")
    p.add_argument("--look")
    p.add_argument("--expect")
    p.add_argument("--look-limit", type=float, default=60)
    p.add_argument("job")
    p.add_argument("rest", nargs="*")
    a = p.parse_args(own)
    if a.settle and (cmd or len(a.rest) != 2 or a.rest[0] not in ("sent", "unsent") or not a.rest[1].strip()):
        p.error('--settle needs: JOB sent|unsent "what you saw"')
    if a.settle and a.look is not None:
        p.error("--look and --settle don't go together")
    if (a.look is None) != (a.expect is None) or a.expect is not None and not a.expect.strip():
        p.error("--look needs --expect TEXT, the line that proves it went out, and the other way round")
    if not 0 < a.look_limit <= 86400:
        p.error("--look-limit is a number of seconds, more than 0 and at most a day")
    if not a.settle and (a.rest or not cmd):
        p.error("put -- before the command")
    if not a.job.strip():
        p.error("JOB is empty")
    try:
        import fcntl
    except ImportError:
        p.error("no fcntl on this system")
    os.makedirs(a.dir, exist_ok=True)
    path = os.path.join(a.dir, hashlib.sha256(a.job.encode()).hexdigest()[:32])
    with open(path, "a+", encoding="utf-8") as fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | (fcntl.LOCK_NB if a.settle else 0))
        except BlockingIOError:
            print("an earlier try still runs. Look again when it has ended.", file=sys.stderr)
            return 24
        fh.seek(0)
        was = (fh.read().strip().splitlines() or [""])[-1]
        if a.settle:
            note(fh, "%s %s settled by hand: %s" % ("done" if a.rest[0] == "sent" else "unsent", now(), a.rest[1]))
            print("was: %s" % (was or "nothing noted"))
            return 0
        if was.startswith("done"):
            print("ALREADY DONE, nothing ran: %s" % was, file=sys.stderr)
            return refused(a.dir, 21, was, a.job)
        if was and not was.startswith("unsent"):
            if a.look:
                if a.expect.strip() in ask(a.look, a.look_limit):
                    note(fh, "done %s found by --look: %s" % (now(), a.expect[:200]))
                    print("FOUND, noted as done, nothing sent: %s" % a.expect[:200], file=sys.stderr)
                    return 21
            print("MAY HAVE GONE OUT, nothing ran: %s. Look first, then --settle." % was, file=sys.stderr)
            return refused(a.dir, 22, was, a.job)
        note(fh, "trying %s %s" % (now(), a.job))
        held = fcntl.fcntl(fh, fcntl.F_DUPFD, 100)  # a high number, so a script using 3 to 9 keeps it
        try:
            code = subprocess.run(cmd, pass_fds=(held,)).returncode
        except OSError as e:
            note(fh, "unsent %s the command never started: %s" % (now(), e))
            print("the command never started: %s" % e, file=sys.stderr)
            return 2
        if code:
            note(fh, "failed %s exit %d %s" % (now(), code, a.job))
            fcntl.flock(fh, fcntl.LOCK_UN)
            print("the command failed (exit %d). It may still have gone out: look, then --settle." % code, file=sys.stderr)
            return 23
        note(fh, "done %s %s" % (now(), a.job))
        fcntl.flock(fh, fcntl.LOCK_UN)  # something the command left running in the background would keep it
        return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
