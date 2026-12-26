#!/usr/bin/env python3
"""Blind cases for keyscan.py --known, written from the README only.

usage: python3 cases.py <path-to-keyscan.py>
"""
import os
import shutil
import subprocess
import sys
import tempfile

KEY = "gh" + "p_" + "abcdefghijklmnopqrstuvwxyzABCDEFGHIJ"  # fake, joined at run time
BIN = bytes(range(256)) * 40          # not text
CHANGED = BIN + b"\x01changed"        # other bytes, still not text
OTHER = bytes(reversed(range(256))) * 40
LIST = "known-files.txt"
ON_LIST_1 = "1 not text but on the list"
ON_LIST_2 = "2 not text but on the list"
OTHER_BYTES = "(on the list with other bytes)"


class Skip(Exception):
    pass


def put(d, name, data):
    path = os.path.join(d, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    return path


def sums(d, *args):
    """Output of the real sha256sum, run in folder d."""
    return subprocess.run(["sha256sum", *args], cwd=d, check=True,
                          stdout=subprocess.PIPE).stdout


def run(args, expect, has=(), lacks=(), last_has=()):
    return {"args": args, "expect": expect, "has": has, "lacks": lacks,
            "last_has": last_has}


def std(expect, **kw):
    return run(["--known", LIST, "."], expect, **kw)


# ---------------------------------------------------------------- promised

def documented_command(d):
    put(d, "docs/logo.png", BIN)
    put(d, LIST, b"# looked at these\n\n" + sums(d, "docs/logo.png") + b"\n# end\n")
    return [std(0, has=[ON_LIST_1], lacks=["NOT TEXT"])]


def binary_mode_name_with_spaces(d):
    put(d, "my docs/the logo (1).png", BIN)
    line = sums(d, "-b", "my docs/the logo (1).png")
    assert b" *my docs/" in line
    put(d, LIST, line)
    return [std(0, has=[ON_LIST_1])]


def binary_mode_changed_says_other_bytes(d):
    put(d, "logo.png", BIN)
    put(d, LIST, sums(d, "-b", "logo.png"))
    put(d, "logo.png", CHANGED)
    return [std(2, has=["NOT TEXT", OTHER_BYTES])]


def escaped_backslash_and_newline_names(d):
    a, b = "back\\slash.bin", "new\nline.bin"
    put(d, a, BIN)
    put(d, b, OTHER)
    lines = sums(d, a, b)
    assert lines.startswith(b"\\"), lines
    put(d, LIST, lines)
    return [std(0, has=[ON_LIST_2])]


def escaped_name_changed_says_other_bytes(d):
    name = "back\\slash.bin"
    put(d, name, BIN)
    put(d, LIST, sums(d, name))
    put(d, name, CHANGED)
    return [std(2, has=["NOT TEXT", OTHER_BYTES])]


def crlf_list_one_same_one_changed(d):
    put(d, "same.png", BIN)
    put(d, "moved.png", OTHER)
    text = b"# windows editor\n\n" + sums(d, "same.png", "moved.png")
    put(d, LIST, text.replace(b"\n", b"\r\n"))
    put(d, "moved.png", CHANGED)
    return [std(2, has=["NOT TEXT", OTHER_BYTES, ON_LIST_1])]


def renamed_copy_of_file_listed_by_absolute_path(d):
    orig = put(d, "orig.png", BIN)
    put(d, LIST, sums(d, orig))
    os.makedirs(os.path.join(d, "elsewhere"))
    os.rename(orig, os.path.join(d, "elsewhere", "renamed.dat"))
    return [std(0, has=[ON_LIST_1])]


def listed_dot_slash_scanned_absolute_changed(d):
    put(d, "docs/logo.png", BIN)
    put(d, LIST, sums(d, "./docs/logo.png"))
    put(d, "docs/logo.png", CHANGED)
    return [run(["--known", LIST, os.path.join(d, "docs")], 2,
                has=["NOT TEXT", OTHER_BYTES])]


def listed_file_with_plain_key(d):
    put(d, "blob.bin", BIN + b"\n" + KEY.encode() + b"\n" + BIN)
    put(d, LIST, sums(d, "blob.bin"))
    return [std(1, has=["blob.bin:"])]


def same_basename_elsewhere_not_listed(d):
    put(d, "a/logo.png", BIN)
    put(d, "b/logo.png", OTHER)
    put(d, LIST, sums(d, "a/logo.png"))
    return [std(2, has=["NOT TEXT", ON_LIST_1], lacks=[OTHER_BYTES])]


def empty_list(d):
    put(d, "logo.png", BIN)
    put(d, LIST, b"")
    return [std(2, has=["NOT TEXT", "logo.png"], lacks=[OTHER_BYTES])]


def missing_list_or_folder_as_list(d):
    put(d, "secret.txt", ("token " + KEY + "\n").encode())
    os.makedirs(os.path.join(d, "adir"))
    return [run(["--known", "nope.txt", "."], 2, lacks=["secret.txt:", "Traceback"]),
            run(["--known", "adir", "."], 2, lacks=["secret.txt:", "Traceback"])]


def malformed_line_stops_before_scan(d):
    put(d, "secret.txt", ("token " + KEY + "\n").encode())
    put(d, "logo.png", BIN)
    put(d, LIST, sums(d, "logo.png") + b"docs/other.png looked at it\n")
    return [std(2, lacks=["secret.txt:", "Traceback"])]


def _linked(d):
    put(d, "repo/logo.png", BIN)
    put(d, "outside/note.txt", b"nothing here\n")
    os.symlink(os.path.join("..", "outside"), os.path.join(d, "repo", "linkdir"))
    put(d, LIST, sums(d, "repo/logo.png"))


def linked_folder_with_only_known(d):
    _linked(d)
    return [run(["--known", LIST, "repo"], 0, has=[ON_LIST_1], last_has=["link"])]


def linked_folder_with_strict_and_known(d):
    _linked(d)
    return [run(["--strict", "--known", LIST, "repo"], 2, has=["linkdir"])]


def listed_file_over_50mb(d):
    path = put(d, "big.bin", b"")
    os.truncate(path, 51 * 1024 * 1024)
    put(d, LIST, sums(d, "big.bin"))
    return [std(2, has=["big.bin"], lacks=[ON_LIST_1])]


def listed_file_without_read_permission(d):
    path = put(d, "locked.png", BIN)
    put(d, LIST, sums(d, "locked.png"))
    os.chmod(path, 0)
    try:
        open(path, "rb").close()
    except PermissionError:
        return [std(2, has=["locked.png"], lacks=[ON_LIST_1, "Traceback"])]
    raise Skip("this user can read a mode-000 file (root?)")


def latin1_file_name_listed(d):
    name = os.fsdecode(b"caf\xe9.png")
    put(d, name, BIN)
    put(d, LIST, sums(d, name))
    return [std(0, has=[ON_LIST_1], lacks=["Traceback"])]


def latin1_name_changed_no_crash(d):
    name = os.fsdecode(b"caf\xe9.png")
    put(d, name, BIN)
    put(d, LIST, sums(d, name))
    put(d, name, CHANGED)
    return [std(2, has=["NOT TEXT", OTHER_BYTES], lacks=["Traceback"])]


# ------------------------------------------------------------ README silent

def uppercase_hash(d):
    put(d, "logo.png", BIN)
    digest, rest = sums(d, "logo.png").split(b" ", 1)
    put(d, LIST, digest.upper() + b" " + rest)
    return [std(0, has=[ON_LIST_1])]


def list_with_utf8_bom(d):
    put(d, "logo.png", BIN)
    put(d, LIST, b"\xef\xbb\xbf" + sums(d, "logo.png"))
    return [std(0, has=[ON_LIST_1])]


def tag_format_line(d):
    put(d, "logo.png", BIN)
    line = sums(d, "--tag", "logo.png")
    assert line.startswith(b"SHA256 ("), line
    put(d, LIST, line)
    return [std(2, lacks=["Traceback"])]


def strict_and_known_both_orders(d):
    put(d, "logo.png", BIN)
    put(d, LIST, sums(d, "logo.png"))
    return [run(["--strict", "--known", LIST, "."], 0),
            run(["--known", LIST, "--strict", "."], 0)]


def known_after_path_and_without_value(d):
    put(d, "logo.png", BIN)
    put(d, LIST, sums(d, "logo.png"))
    return [run([".", "--known", LIST], 0, has=[ON_LIST_1]),
            run([".", "--known"], 2, lacks=["Traceback"])]


def known_given_twice(d):
    put(d, "a.png", BIN)
    put(d, "b.png", OTHER)
    put(d, "one.txt", sums(d, "a.png"))
    put(d, "two.txt", sums(d, "b.png"))
    return [run(["--known", "one.txt", "--known", "two.txt", "."], 0,
                has=[ON_LIST_2])]


PROMISED = [
    documented_command,
    binary_mode_name_with_spaces,
    binary_mode_changed_says_other_bytes,
    escaped_backslash_and_newline_names,
    escaped_name_changed_says_other_bytes,
    crlf_list_one_same_one_changed,
    renamed_copy_of_file_listed_by_absolute_path,
    listed_dot_slash_scanned_absolute_changed,
    listed_file_with_plain_key,
    same_basename_elsewhere_not_listed,
    empty_list,
    missing_list_or_folder_as_list,
    malformed_line_stops_before_scan,
    linked_folder_with_only_known,
    linked_folder_with_strict_and_known,
    listed_file_over_50mb,
    listed_file_without_read_permission,
    latin1_file_name_listed,
    latin1_name_changed_no_crash,
]

SILENT = [
    uppercase_hash,
    list_with_utf8_bom,
    tag_format_line,
    strict_and_known_both_orders,
    known_after_path_and_without_value,
    known_given_twice,
]


def one_case(tool, case):
    """Return (ok, expected exits, got exits, last line, reasons)."""
    d = os.path.realpath(tempfile.mkdtemp(prefix="keyscan-case-"))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    expected, got, why, last = [], [], [], ""
    try:
        for r in case(d):
            expected.append(str(r["expect"]))
            try:
                p = subprocess.run([sys.executable, tool, *r["args"]], cwd=d, env=env,
                                   stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, timeout=120)
            except subprocess.TimeoutExpired:
                got.append("timeout")
                why.append("timeout")
                continue
            out = p.stdout.decode("utf-8", "backslashreplace")
            lines = [x for x in out.split("\n") if x.strip()]
            last = lines[-1] if lines else "(no output)"
            got.append(str(p.returncode))
            if p.returncode != r["expect"]:
                why.append("exit")
            why += ["missing %r" % s for s in r["has"] if s not in out]
            why += ["unwanted %r" % s for s in r["lacks"] if s in out]
            why += ["last line lacks %r" % s for s in r["last_has"]
                    if s not in last.lower()]
            if KEY in out:
                why.append("whole key printed")
    finally:
        for root, _dirs, files in os.walk(d):
            for name in files:
                path = os.path.join(root, name)
                if not os.path.islink(path):
                    os.chmod(path, 0o600)
        shutil.rmtree(d, ignore_errors=True)
    return not why, ",".join(expected), ",".join(got), last, why


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 cases.py <path-to-keyscan.py>")
    tool = os.path.abspath(sys.argv[1])
    if not os.path.isfile(tool):
        sys.exit("no such file: " + tool)
    failed = 0
    for silent, group in ((False, PROMISED), (True, SILENT)):
        passed = total = 0
        for case in group:
            name = case.__name__ + (" (README silent)" if silent else "")
            try:
                ok, expected, got, last, why = one_case(tool, case)
            except Skip as e:
                print("skip %s: %s" % (name, e))
                continue
            except Exception as e:  # the case itself broke
                ok, expected, got, last, why = False, "?", "?", "", [repr(e)]
            total += 1
            passed += ok
            line = "%-4s %s | expected %s | got %s | %s" % (
                "ok" if ok else "FAIL", name, expected, got, last)
            if why:
                line += "  [" + "; ".join(why) + "]"
            print(line.encode("ascii", "backslashreplace").decode("ascii"))
        if silent:
            print("README silent (not in N/M): %d/%d" % (passed, total))
        else:
            failed = total - passed
            promised_result = "%d/%d" % (passed, total)
    print(promised_result)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
