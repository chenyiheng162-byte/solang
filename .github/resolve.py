"""Resolve merge conflicts in two Soroban test files; exit 1 for anything it does not understand.

mod.rs: keep the `mod x;` lines of both sides, sorted within the conflict.
auth.rs: join the `use crate::{..}` lines of both sides, keep every other `use` line once.
"""
import re
import sys

path = sys.argv[1]
text = open(path, encoding="utf-8").read()
CONFLICT = re.compile(
    r"^<<<<<<< [^\n]*\n(.*?)(?:^\|\|\|\|\|\|\| [^\n]*\n.*?)?^=======\n(.*?)^>>>>>>> [^\n]*\n",
    re.S | re.M,
)


def join(match):
    lines = list(dict.fromkeys((match[1] + match[2]).splitlines()))
    if path.endswith("mod.rs"):
        if not all(re.fullmatch(r"mod \w+;", line) for line in lines):
            sys.exit(f"{path}: conflict in something other than mod lines")
        return "".join(line + "\n" for line in sorted(lines))
    names, rest = set(), []
    for line in lines:
        single = re.fullmatch(r"use crate::(\w+);", line)
        group = re.fullmatch(r"use crate::\{([\w, ]+)\};", line)
        if single or group:
            names.update(n.strip() for n in (single or group)[1].split(",") if n.strip())
        elif re.fullmatch(r"use [\w:]+;", line):
            rest.append(line)
        else:
            sys.exit(f"{path}: conflict outside the imports")
    out = []
    if names:
        ordered = sorted(names, key=lambda n: (n.isupper(), n))
        out = [f"use crate::{{{', '.join(ordered)}}};" if len(ordered) > 1 else f"use crate::{ordered[0]};"]
    return "".join(line + "\n" for line in out + sorted(rest))


text = CONFLICT.sub(join, text)
if re.search(r"^(<<<<<<<|=======|>>>>>>>)", text, re.M):
    sys.exit(f"{path}: conflict markers left")
open(path, "w", encoding="utf-8").write(text)
