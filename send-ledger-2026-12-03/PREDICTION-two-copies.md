# Two copies at once: a guess, written 2026-12-25 before any run

`sendcheck.py` reads the ledger and answers. It takes no lock. So if a restart leaves two copies of the
same job running, both can read "nothing sent yet", both get SEND, and both post. I haven't run this.
The question came from someone else's post about an agent that paid twice.

`two_copies.py`, 200 rounds each, two processes let go together, a file standing in for the platform:

| Row | How each copy works | My guess: rounds that posted twice |
|---|---|---|
| A | ask sendcheck, write the attempt line, post | 100 or more of 200 |
| B | first create a claim file named after the job, stop if it exists, then as A | 0 |
| C | as B, but each copy makes up its own job name | 200 |
| D | as A, but one copy starts after the other has finished | 0 |

If A comes out under 100 my guess was wrong, though any number above 0 is a real double post.
