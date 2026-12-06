import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px

LABEL = "Speed (units not stated in dataset)"


def make_static_graphs(df, out_dir="outputs/static"):
    """Three static graphs from the cleaned, filtered data."""
    os.makedirs(out_dir, exist_ok=True)
    n = len(df)
    tag = f"n={n}, 20-220 s"

    plt.scatter(df["speed"], df["steering"], s=8)
    plt.xlabel(LABEL)
    plt.ylabel("Steering angle (0 = straight)")
    plt.title(f"Steering Angle vs Speed ({tag})")
    plt.savefig(f"{out_dir}/scatter_steering_speed.png", dpi=150)
    plt.close()

    left = df[df["steering"] < 0]["speed"]
    right = df[df["steering"] > 0]["speed"]
    plt.boxplot([left, right], tick_labels=[f"Left turns (n={len(left)})", f"Right turns (n={len(right)})"])
    plt.ylabel(LABEL)
    plt.title("Speed During Left vs Right Turns")
    plt.savefig(f"{out_dir}/boxplot_left_right.png", dpi=150)
    plt.close()

    plt.hist(df["speed"], bins=30)
    plt.xlabel(LABEL)
    plt.ylabel("Number of observations")
    plt.title(f"Distribution of Speed ({tag})")
    plt.savefig(f"{out_dir}/histogram_speed.png", dpi=150)
    plt.close()


def make_animations(df, out_dir="outputs/animations"):
    """Two playable Plotly animations from the cleaned, filtered data."""
    os.makedirs(out_dir, exist_ok=True)
    df = df.copy().sort_values("elapsed_s")

    # Animation 1: steering vs speed, one frame per 20-second window
    df["window"] = (df["elapsed_s"] // 20 * 20).astype(int)
    df["window_label"] = df["window"].astype(str) + "-" + (df["window"] + 20).astype(str) + " s"
    fig1 = px.scatter(
        df.sort_values("window"), x="speed", y="steering", animation_frame="window_label",
        range_x=[0, df["speed"].max() + 1], range_y=[-1.1, 1.1],
        labels={"speed": "Speed (units not stated)", "steering": "Steering angle (0 = straight)"},
        title="Steering vs Speed by 20-second window of the drive",
    )
    fig1.write_html(f"{out_dir}/animation_time_windows.html")

    # Animation 2: speed over time, revealed cumulatively
    first = int(df["elapsed_s"].min() // 20 * 20) + 20
    last = int(df["elapsed_s"].max() // 20 * 20) + 20
    frames = []
    for end in range(first, last + 1, 20):
        part = df[df["elapsed_s"] <= end].copy()
        part["frame"] = "up to " + str(end) + " s"
        frames.append(part)
    fig2 = px.line(
        pd.concat(frames), x="elapsed_s", y="speed", animation_frame="frame",
        range_x=[df["elapsed_s"].min(), df["elapsed_s"].max() + 5], range_y=[0, df["speed"].max() + 1],
        labels={"elapsed_s": "Elapsed time (s)", "speed": "Speed (units not stated)"},
        title="Speed over the drive, revealed cumulatively",
    )
    fig2.write_html(f"{out_dir}/animation_cumulative_speed.html")