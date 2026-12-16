"""Count nonblank physical runtime lines and print the lab cost scenarios."""
from pathlib import Path
import subprocess
import math

ROOT = Path(__file__).resolve().parents[1]


def measure():
    groups = {"Client": [], "Server": [], "SQL": []}
    files = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True)
    for name in files.splitlines():
        path = Path(name)
        if name in ("index.html", "nexus.html") or (
            path.parent == Path("static") and path.suffix in (".js", ".css")
        ):
            group = "Client"
        elif len(path.parts) == 1 and path.suffix == ".py":
            group = "Server"
        elif name in ("sql/schema.sql", "sql/triggers.sql"):
            group = "SQL"
        else:
            continue
        lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
        groups[group].append((name, sum(bool(line.strip()) for line in lines)))
    return groups


def estimates(size):
    factor = 0.91**3 * 0.86
    for mode, a, ai, b, d in (
        ("Organic", 2.4, 3.2, 1.05, 0.38),
        ("Semi-detached", 3.0, 3.0, 1.12, 0.35),
        ("Embedded", 3.6, 2.8, 1.20, 0.32),
    ):
        for model, coefficient in (("Basic", a), ("Intermediate", ai*factor)):
            effort = coefficient * size**b
            duration = 2.5 * effort**d
            yield mode, model, effort, duration, effort/duration, math.ceil(effort/duration), round(30000*effort)


if __name__ == "__main__":
    total = 0
    for group, entries in measure().items():
        count = sum(n for _, n in entries)
        print(group, count, entries)
        total += count
    print("Nonblank lines including comments", total, "KLOC", total/1000)
    print("Assumed EAF", 0.91**3 * 0.86)
    print("Mode, model, person-months, months, mean staff, ceiling, INR")
    for row in estimates(total/1000):
        print(*row)
