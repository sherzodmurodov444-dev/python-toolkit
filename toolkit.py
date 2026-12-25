"""Four offline tools for Python 3.10+ (standard library only).

python toolkit.py expenses --add Transport 4500 --budget 500000
python toolkit.py csv sample.csv
python toolkit.py cards --add Buch kitob
python toolkit.py cards
python toolkit.py tasks --add "Python mashqi" --priority 3
python toolkit.py tasks --done 1 --all

Run each command with --help for options.
Keep the local toolkit.sqlite3 database private.
"""

import argparse
import csv
import sqlite3
from collections import Counter
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import median


def expenses(db, args):
    """Record whole sums and report monthly totals by category."""
    db.execute("CREATE TABLE IF NOT EXISTS costs(day TEXT, category TEXT, amount INTEGER)")
    if args.add:
        category, raw = args.add
        amount = int(raw)
        if not category.strip() or not 0 < amount <= 10**15:
            raise ValueError("Kategoriya va musbat summa kiriting")
        db.execute("INSERT INTO costs VALUES (?, ?, ?)",
                   (args.day.isoformat(), category.strip().casefold(), amount))
    month = args.day.strftime("%Y-%m")
    rows = db.execute(
        "SELECT category, SUM(amount) FROM costs WHERE day LIKE ? "
        "GROUP BY category ORDER BY 2 DESC", (month + "-%",)
    ).fetchall()
    total = sum(value for _, value in rows)
    print(f"{month} | Jami: {total:,} so'm")
    for name, value in rows:
        print(f"{name}: {value:,} ({value / total:.1%})")
    if args.budget is not None:
        print(f"Qoldiq: {args.budget - total:,} so'm")


def profile(args):
    """Report missing values and numeric or categorical summaries."""
    with args.file.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, delimiter=args.sep, strict=True)
        headers = next(reader, [])
        if not headers:
            raise ValueError("CSV sarlavhasi yo'q")
        columns = [Counter() for _ in headers]
        size = 0
        for row in reader:
            if len(row) != len(headers):
                raise ValueError(f"{reader.line_num}-qatorda ustunlar soni xato")
            size += 1
            for counts, value in zip(columns, row):
                counts[value.strip()] += 1
    print(f"{size} qator, {len(headers)} ustun")
    for name, counts in zip(headers, columns):
        missing = counts.pop("", 0)
        print(f"{name} | bo'sh: {missing}, noyob: {len(counts)}")
        if not counts:
            continue
        try:
            numbers = [Decimal(x) for x in counts.elements()]
            if not all(x.is_finite() for x in numbers):
                raise InvalidOperation
            print(f"  min={min(numbers)}, median={median(numbers)}, max={max(numbers)}")
        except InvalidOperation:
            print("  Top 3:", counts.most_common(3))


def cards(db, args):
    """Schedule correct answers at increasing intervals."""
    db.execute("CREATE TABLE IF NOT EXISTS cards("
               "word TEXT PRIMARY KEY, answer TEXT, due TEXT, gap INTEGER)")
    today = date.today()
    if args.add:
        word, answer = (part.strip() for part in args.add)
        if not word or not answer:
            raise ValueError("So'z va tarjima kerak")
        db.execute("INSERT OR REPLACE INTO cards VALUES (?, ?, ?, 0)",
                   (word, answer, today.isoformat()))
        print("Saqlandi:", word)
        return
    rows = db.execute("SELECT word, answer, gap FROM cards WHERE due <= ? "
                      "ORDER BY due, word LIMIT ?", (today.isoformat(), args.limit)).fetchall()
    score = 0
    for word, answer, gap in rows:
        correct = input(f"{word} > ").strip().casefold() == answer.casefold()
        score += correct
        gap = min(90, max(1, gap * 2)) if correct else 0
        due = today + timedelta(days=gap)
        print("To'g'ri" if correct else f"Javob: {answer}", "| Takrorlash:", due)
        db.execute("UPDATE cards SET due=?, gap=? WHERE word=?", (due.isoformat(), gap, word))
    print(f"Natija: {score}/{len(rows)}" if rows else "Bugun kartalar yo'q")


def tasks(db, args):
    """Sort pending work by deadline and priority."""
    db.execute("CREATE TABLE IF NOT EXISTS tasks("
               "id INTEGER PRIMARY KEY, title TEXT, due TEXT, priority INTEGER, done INTEGER)")
    if args.add is not None:
        if not args.add.strip():
            raise ValueError("Vazifa nomi kerak")
        db.execute("INSERT INTO tasks(title, due, priority, done) VALUES (?, ?, ?, 0)",
                   (args.add.strip(), args.due.isoformat(), args.priority))
    elif args.done is not None:
        if not db.execute("UPDATE tasks SET done=1 WHERE id=? AND done=0", (args.done,)).rowcount:
            raise ValueError("Ochiq vazifa topilmadi")
    rows = db.execute("SELECT id, title, due, priority, done FROM tasks "
                      "WHERE done=0 OR ? ORDER BY done, due, priority DESC, id", (args.all,))
    for key, title, due, priority, done in rows:
        days = (date.fromisoformat(due) - date.today()).days
        status = "Tayyor" if done else f"{days} kun" if days >= 0 else "Kechikdi"
        print(f"#{key} [{status}] {due} P{priority} | {title}")


def main():
    parser = argparse.ArgumentParser(description="Python yordamchi dasturlari")
    parser.add_argument("--db", default="toolkit.sqlite3")
    apps = parser.add_subparsers(dest="app", required=True)
    cost = apps.add_parser("expenses", help="Oylik xarajatlar")
    cost.add_argument("--add", nargs=2, metavar=("CATEGORY", "UZS"))
    cost.add_argument("--day", type=date.fromisoformat, default=date.today())
    cost.add_argument("--budget", type=int)
    table = apps.add_parser("csv", help="CSV tahlili")
    table.add_argument("file", type=Path)
    table.add_argument("--sep", default=",")
    quiz = apps.add_parser("cards", help="Lug'at mashqi")
    quiz.add_argument("--add", nargs=2, metavar=("WORD", "ANSWER"))
    quiz.add_argument("--limit", type=int, default=10)
    plan = apps.add_parser("tasks", help="Vazifalar")
    action = plan.add_mutually_exclusive_group()
    action.add_argument("--add")
    action.add_argument("--done", type=int)
    plan.add_argument("--due", type=date.fromisoformat, default=date.today())
    plan.add_argument("--priority", type=int, choices=[1, 2, 3], default=2)
    plan.add_argument("--all", action="store_true")
    args = parser.parse_args()
    try:
        if args.app == "csv":
            if len(args.sep) != 1:
                raise ValueError("Bitta ajratgich kiriting")
            profile(args)
        else:
            with sqlite3.connect(args.db) as db:
                {"expenses": expenses, "tasks": tasks, "cards": cards}[args.app](db, args)
    except (ValueError, OSError, sqlite3.Error, csv.Error, EOFError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
