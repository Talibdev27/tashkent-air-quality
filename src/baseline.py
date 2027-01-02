"""Score the simplest forecast: "tomorrow will be like today". Every model must beat it.

Build the daily tables first:  docker compose run --rm dbt build
Run:  python3 src/baseline.py
"""
from get_air import WHO_DAILY_LIMIT
from save_air import connect

# 2026 is the exam: no model may learn from these days.
# Use only the days that have the answer and all clues, so every model gets the same exam.
# "table IS NOT NULL" is true only if every column of the row has a value.
TEST_DAYS = """
SELECT is_unhealthy, pm2_5_1_day_ago
FROM analytics.air_features
WHERE day >= '2026-01-01' AND day < '2027-01-01'
  AND air_features IS NOT NULL
ORDER BY day
"""


def count_results(answers, predictions):
    """Compare each prediction with the answer. True means "unhealthy"."""
    pairs = list(zip(answers, predictions))
    return {
        "hit": pairs.count((True, True)),            # unhealthy, and we said so
        "missed": pairs.count((True, False)),        # unhealthy, but we said OK
        "false_alarm": pairs.count((False, True)),   # OK, but we said unhealthy
        "correct_ok": pairs.count((False, False)),   # OK, and we said so
    }


def divide(top, bottom):
    return top / bottom if bottom else 0.0  # no division by zero


def get_scores(counts):
    hit, missed, false_alarm = counts["hit"], counts["missed"], counts["false_alarm"]
    return {
        "accuracy": divide(hit + counts["correct_ok"], sum(counts.values())),
        "precision": divide(hit, hit + false_alarm),  # of our alarms, how many were right?
        "recall": divide(hit, hit + missed),          # of the unhealthy days, how many did we find?
        "f1": divide(2 * hit, 2 * hit + false_alarm + missed),  # precision and recall in one number
    }


def print_report(name, answers, predictions):
    counts = count_results(answers, predictions)
    print(f"\n{name}")
    print(f"{'':20}{'we said unhealthy':>20}{'we said OK':>14}")
    print(f"{'really unhealthy':20}{counts['hit']:>20}{counts['missed']:>14}")
    print(f"{'really OK':20}{counts['false_alarm']:>20}{counts['correct_ok']:>14}")
    print("  ".join(f"{score} {value:.3f}" for score, value in get_scores(counts).items()))


def main():
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute(TEST_DAYS)
            rows = cur.fetchall()
    finally:
        conn.close()
    if not rows:
        raise SystemExit("No days of 2026 found. Load the data and run dbt build first.")
    answers = [is_unhealthy for is_unhealthy, _ in rows]
    print(f"{len(rows)} days of 2026, {sum(answers)} of them unhealthy")
    print_report("Always say unhealthy", answers, [True] * len(rows))
    print_report("Same as yesterday", answers, [pm2_5 > WHO_DAILY_LIMIT for _, pm2_5 in rows])


if __name__ == "__main__":
    main()
