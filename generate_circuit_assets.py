import os

import fastf1
import matplotlib.pyplot as plt
import numpy as np


# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

SEASON = 2025
ASSETS_DIR = "assets"
CACHE_DIR = "fastf1_cache"

os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

fastf1.Cache.enable_cache(CACHE_DIR)


# ---------------------------------------------------------
# LOAD SEASON SCHEDULE
# ---------------------------------------------------------

schedule = fastf1.get_event_schedule(
    SEASON,
    include_testing=False,
)

print(f"Generating circuit outlines for {SEASON}...")


# ---------------------------------------------------------
# GENERATE ONE OUTLINE PER GRAND PRIX
# ---------------------------------------------------------

for _, event in schedule.iterrows():

    round_number = event.get("RoundNumber")
    event_name = event.get("EventName")

    if (
        round_number is None
        or int(round_number) == 0
    ):
        continue

    print(f"Processing: {event_name}")

    try:

        session = fastf1.get_session(
            SEASON,
            int(round_number),
            "R",
        )

        session.load(
            laps=True,
            telemetry=True,
            weather=False,
            messages=False,
        )

        fastest_lap = session.laps.pick_fastest()

        telemetry = fastest_lap.get_telemetry()

        if telemetry.empty:
            print(
                f"Skipped {event_name}: "
                "no telemetry available."
            )
            continue

        x = telemetry["X"].to_numpy()
        y = telemetry["Y"].to_numpy()

        # Centre the circuit around the origin
        x = x - np.mean(x)
        y = y - np.mean(y)

        # Create transparent circuit image
        fig, ax = plt.subplots(
            figsize=(6, 4),
        )

        fig.patch.set_alpha(0)
        ax.set_facecolor("none")

        ax.plot(
            x,
            y,
            linewidth=5,
            color="white",
        )

        ax.set_aspect(
            "equal",
            adjustable="box",
        )

        ax.axis("off")

        # Create a safe filename
        safe_name = (
            event_name
            .lower()
            .replace(" ", "_")
            .replace("/", "_")
        )

        output_path = os.path.join(
            ASSETS_DIR,
            f"{safe_name}.png",
        )

        plt.savefig(
            output_path,
            transparent=True,
            bbox_inches="tight",
            pad_inches=0.15,
            dpi=200,
        )

        plt.close(fig)

        print(
            f"Saved: {output_path}"
        )

    except Exception as error:

        print(
            f"Could not generate {event_name}: "
            f"{error}"
        )


print("Circuit asset generation complete.")