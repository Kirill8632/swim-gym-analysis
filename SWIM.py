import pandas as pd
import matplotlib.pyplot as plt


df = pd.read_csv("swim.csv")


df["date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["date"])


def parse_time(t):
    if pd.isna(t):
        return None
    s = str(t).strip().replace(",", ".")
    if ":" in s:
        parts = s.split(":")
        try:
            return float(parts[0]) * 60 + float(parts[1])
        except:
            return None
    if s.count(".") == 2:
        parts = s.split(".")
        try:
            return float(parts[0]) * 60 + float(parts[1] + "." + parts[2])
        except:
            return None
    try:
        return float(s)
    except:
        return None

df["time_sec"] = df["time"].apply(parse_time)


control = df[df["control_point"] == 1].copy()
control = control.dropna(subset=["time_sec"])
control = control[control["time_sec"] > 0]


freestyle = control[
    (control["stroke"].astype(str).str.lower().str.contains("freestyle")) &
    (control["distance"].isin([25, 50, 100]))
].copy()


for dist, color, title in [
    (25, "tab:green", "25 м кроль"),
    (50, "tab:blue", "50 м кроль"),
    (100, "tab:red", "100 м кроль"),
]:
    subset = freestyle[freestyle["distance"] == dist].sort_values("date")
    if subset.empty:
        continue

    plt.figure(figsize=(12, 6))
    plt.plot(subset["date"], subset["time_sec"], marker="o", color=color, label="тренировка")

    competition = subset[subset["session_type"] == "competition"]
    if not competition.empty:
        plt.scatter(competition["date"], competition["time_sec"],
                    color="gold", edgecolors="black", s=150, marker="*",
                    zorder=5, label="соревнование")

    for x, y in zip(subset["date"], subset["time_sec"]):
        plt.annotate(f"{y:.2f}", (x, y), textcoords="offset points",
                     xytext=(0, 10), ha="center", fontsize=9)

    plt.gca().invert_yaxis()
    plt.title(f"{title} — {len(subset)} точек")
    plt.xlabel("Дата")
    plt.ylabel("Время (сек), меньше = выше")
    plt.legend()
    plt.grid(True)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"swim_{dist}m_control.png", dpi=150)
    plt.show()


dist = df.copy()
dist["total_distance"] = pd.to_numeric(dist["total_distance"], errors="coerce")
dist = dist.dropna(subset=["total_distance"])

dist = dist.groupby("date", as_index=False)["total_distance"].max().sort_values("date")
dist["cumulative_km"] = dist["total_distance"].cumsum() / 1000.0

print("Тренировок с дистанцией:", len(dist))
print("Итоговый км:", round(dist["cumulative_km"].iloc[-1], 2))

plt.figure(figsize=(12, 5))
plt.plot(dist["date"], dist["cumulative_km"], marker="o", color="tab:orange")
plt.title(f"Накопительный километраж — {dist['cumulative_km'].iloc[-1]:.1f} км")
plt.xlabel("Дата")
plt.ylabel("Км")
plt.grid(True)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("swim_cumulative_km.png", dpi=150)
plt.show()


weekly = dist.copy()
weekly["week"] = weekly["date"].dt.to_period("W").dt.start_time

weekly = weekly.groupby("week", as_index=False)["total_distance"].sum()
weekly["weekly_km"] = weekly["total_distance"] / 1000.0

mean_weekly = weekly["weekly_km"].mean()

plt.figure(figsize=(12, 5))
bars = plt.bar(weekly["week"], weekly["weekly_km"], width=5, color="tab:cyan")

for bar, val in zip(bars, weekly["weekly_km"]):
    plt.annotate(f"{val:.1f}", (bar.get_x() + bar.get_width() / 2, val),
                 textcoords="offset points", xytext=(0, 4), ha="center", fontsize=8)

plt.axhline(mean_weekly, color="red", linestyle="--", linewidth=1.5,
            label=f"среднее {mean_weekly:.1f} км")

plt.title(f"Недельный объём — {weekly['weekly_km'].sum():.1f} км")
plt.xlabel("Неделя")
plt.ylabel("Км")
plt.legend()
plt.grid(True, axis="y")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("swim_weekly_km.png", dpi=150)
plt.show()


train_dates = df[df["session_type"] != "skipped"]["date"].nunique()
skip_dates = df[df["session_type"] == "skipped"]["date"].nunique()

print("\nУникальных тренировок:", train_dates)
print("Уникальных пропусков:", skip_dates)


print("\nКонтрольные точки (кроль 25/50/100):")
print(freestyle[["date", "stroke", "distance", "time", "time_sec", "session_wellbeing", "control_point"]].to_string(index=False))