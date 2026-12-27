import pandas as pd
import matplotlib.pyplot as plt


df = pd.read_csv("gym.csv")


df["date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["date"])


for col in ["weight", "reps", "session_wellbeing"]:
    df[col] = df[col].astype(str).str.replace(",", ".", regex=False)
    df[col] = pd.to_numeric(df[col], errors="coerce")


control = df[df["control_point"] == 1].copy()
control = control.dropna(subset=["weight", "reps"])
control = control[control["reps"] > 0]

strength = control[control["exercise"].isin(["squat", "bench", "deadlift"])].sort_values("date")


for ex, color, title in [
    ("bench", "tab:blue", "Жим (успешные контрольные точки)"),
    ("squat", "tab:red", "Присед (успешные контрольные точки)"),
    ("deadlift", "tab:green", "Становая (успешные контрольные точки)"),
]:
    subset = strength[strength["exercise"] == ex].sort_values("date")

    plt.figure(figsize=(12, 6))
    plt.plot(subset["date"], subset["weight"], marker="o", color=color, label="тренировка")

    competition = subset[subset["session_type"] == "competition"]
    if not competition.empty:
        plt.scatter(competition["date"], competition["weight"],
                    color="gold", edgecolors="black", s=150, marker="*",
                    zorder=5, label="соревнование")

    for x, y in zip(subset["date"], subset["weight"]):
        plt.annotate(f"{y:g}", (x, y), textcoords="offset points",
                     xytext=(0, 10), ha="center", fontsize=9)

    plt.title(f"{title} — {len(subset)} точек")
    plt.xlabel("Дата")
    plt.ylabel("Вес (кг)")
    plt.legend()
    plt.grid(True)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"{ex}_control_success.png", dpi=150)
    plt.show()


total_events = df["date"].nunique()

skipped_dates = df[df["session_type"] == "skipped"]["date"].nunique()
competition_dates = df[df["session_type"] == "competition"]["date"].nunique()

training_dates = df[
    (df["session_type"] != "skipped") &
    (df["session_type"] != "competition")
]["date"].nunique()

# тренировки + соревнования (без пропусков)
active_dates = df[df["session_type"] != "skipped"]["date"].nunique()

print("\n==============================")
print("СОБЫТИЯ (уникальные даты)")
print("==============================")
print("Всего событий (уникальных дат):", total_events)
print("Тренировки (без соревнований и пропусков):", training_dates)
print("Соревнования:", competition_dates)
print("Пропуски:", skipped_dates)
print("Тренировки + соревнования (без пропусков):", active_dates)
print("Проверка: тренировки + соревнования + пропуски =",
      training_dates + competition_dates + skipped_dates)


print("\nКонтрольные точки (успешные):")
print(strength[["date", "exercise", "weight", "reps", "control_point"]].to_string(index=False))