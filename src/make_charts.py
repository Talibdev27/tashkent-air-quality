"""Draw two charts from the database and save them in docs/charts/.

Build the daily tables first:  docker compose run --rm dbt build
Run:  python3 src/make_charts.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw into a file, do not open a window
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from get_air import WHO_DAILY_LIMIT
from save_air import connect

FOLDER = Path(__file__).resolve().parent.parent / "docs" / "charts"
BLUE, TEXT, GRID = "#257de0", "#666666", "#e4e4e4"
SOURCE = "Source: Open-Meteo, an atmosphere model, not a street sensor"

# AVG of 1 (unhealthy) and 0 (OK) is the share of unhealthy days.
MONTHS = """
SELECT to_char(day, 'Mon'), 100 * AVG(is_unhealthy::int)
FROM analytics.air_daily
WHERE is_unhealthy IS NOT NULL
GROUP BY to_char(day, 'Mon'), EXTRACT(month FROM day)
ORDER BY EXTRACT(month FROM day)
"""

# A strange week: the numbers fall to almost 0 and stay there.
STRANGE_WEEK = """
SELECT measured_at, pm2_5
FROM raw_air_hourly
WHERE measured_at >= '2022-12-11' AND measured_at < '2022-12-19'
ORDER BY measured_at
"""


def new_chart(title, y_label):
    """Return an empty chart with a title, a light grid and the source."""
    fig, ax = plt.subplots(figsize=(9, 4.5), layout="constrained")
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_ylabel(y_label, color=TEXT)
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)  # grid behind the data
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(colors=TEXT, length=0)
    fig.supxlabel(SOURCE, fontsize=8, color=TEXT)
    return fig, ax


def save(fig, name):
    fig.savefig(FOLDER / name, dpi=120)
    plt.close(fig)
    print(f"saved docs/charts/{name}")


def draw_months(rows):
    names, percents = zip(*rows)
    percents = [float(p) for p in percents]  # Postgres gives Decimal numbers
    fig, ax = new_chart(f"Unhealthy days in each month (daily mean PM2.5 above {WHO_DAILY_LIMIT} µg/m³)", "% of days")
    bars = ax.bar(names, percents, width=0.45, color=BLUE)
    ax.bar_label(bars, fmt="%.0f%%", padding=3, color=TEXT)
    ax.set_ylim(0, 100)
    save(fig, "unhealthy_days_by_month.png")


def draw_strange_week(rows):
    times, values = zip(*rows)
    fig, ax = new_chart("Hourly PM2.5 in Tashkent, 11 to 18 December 2022", "µg/m³")
    ax.plot(times, values, color=BLUE, linewidth=2)
    ax.set_ylim(bottom=0)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    save(fig, "strange_week_2022_12.png")


def main():
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute(MONTHS)
            months = cur.fetchall()
            cur.execute(STRANGE_WEEK)
            week = cur.fetchall()
    finally:
        conn.close()
    FOLDER.mkdir(parents=True, exist_ok=True)
    draw_months(months)
    draw_strange_week(week)


if __name__ == "__main__":
    main()
