import fastf1
import pandas as pd
import streamlit as st


# ---------------------------------------------------------
# FASTF1 CACHE
# ---------------------------------------------------------
# FastF1 downloads F1 data from the internet.
# This enables a local disk cache so repeated requests
# do not need to download the same data again.
# ---------------------------------------------------------

import os

CACHE_DIR = "fastf1_cache"

if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)

try:
    fastf1.Cache.enable_cache(CACHE_DIR)
except Exception:
    pass


# ---------------------------------------------------------
# SEASONS
# ---------------------------------------------------------

@st.cache_data(ttl=86400)
def get_available_seasons():
    """
    Returns a list of seasons available for the Race IQ MVP.
    """
    current_year = pd.Timestamp.now().year

    # Modern F1 era gives us reliable FastF1 data coverage.
    seasons = list(range(current_year, 2018, -1))

    return seasons


# ---------------------------------------------------------
# SEASON SCHEDULE / RACES / CIRCUITS
# ---------------------------------------------------------

@st.cache_data(ttl=3600)
def get_season_schedule(season):
    """
    Returns the complete F1 event schedule for a season.
    """
    try:
        schedule = fastf1.get_event_schedule(
            season,
            include_testing=False
        )

        return schedule

    except Exception as error:
        print(f"Error loading season schedule: {error}")
        return pd.DataFrame()


@st.cache_data(ttl=3600)
def get_races(season):
    """
    Returns race events for the selected season.
    """
    schedule = get_season_schedule(season)

    if schedule.empty:
        return pd.DataFrame()

    races = schedule[
        schedule["EventFormat"] != "testing"
    ].copy()

    return races


@st.cache_data(ttl=3600)
def get_circuits(season):
    """
    Returns circuit / Grand Prix information for a season.
    """
    races = get_races(season)

    if races.empty:
        return []

    return races["EventName"].dropna().tolist()


# ---------------------------------------------------------
# SESSION LOADER
# ---------------------------------------------------------

@st.cache_resource(ttl=3600)
def load_race_session(season, round_number):
    """
    Loads the Race session for a specific Grand Prix.

    This is the main FastF1 session object used by
    Race IQ for detailed analysis.
    """
    try:
        session = fastf1.get_session(
            season,
            round_number,
            "R"
        )

        session.load(
            laps=False,
            telemetry=False,
            weather=False,
            messages=False
        )

        return session

    except Exception as error:
        print(f"Error loading race session: {error}")
        return None


# ---------------------------------------------------------
# RACE RESULTS
# ---------------------------------------------------------

@st.cache_data(ttl=3600)
def get_race_results(season, round_number):
    """
    Returns race results for a selected Grand Prix.
    """
    session = load_race_session(season, round_number)

    if session is None:
        return pd.DataFrame()

    try:
        results = session.results.copy()

        return results

    except Exception as error:
        print(f"Error loading race results: {error}")
        return pd.DataFrame()


# ---------------------------------------------------------
# DRIVER DATA
# ---------------------------------------------------------

@st.cache_data(ttl=3600)
def get_drivers(season):
    """
    Returns drivers found across completed races
    in the selected season.
    """
    schedule = get_races(season)

    if schedule.empty:
        return pd.DataFrame()

    driver_frames = []

    for _, event in schedule.iterrows():

        round_number = event.get("RoundNumber")

        if pd.isna(round_number) or int(round_number) == 0:
            continue

        try:
            results = get_race_results(
                season,
                int(round_number)
            )

            if not results.empty:

                available_columns = [
                    column
                    for column in [
                        "Abbreviation",
                        "FullName",
                        "DriverNumber",
                        "TeamName"
                    ]
                    if column in results.columns
                ]

                if available_columns:
                    driver_frames.append(
                        results[available_columns]
                    )

        except Exception:
            continue

    if not driver_frames:
        return pd.DataFrame()

    drivers = pd.concat(
        driver_frames,
        ignore_index=True
    )

    if "Abbreviation" in drivers.columns:
        drivers = drivers.drop_duplicates(
            subset=["Abbreviation"]
        )

    return drivers.reset_index(drop=True)


# ---------------------------------------------------------
# CONSTRUCTOR DATA
# ---------------------------------------------------------

@st.cache_data(ttl=3600)
def get_constructors(season):
    """
    Returns constructors found across completed races
    in the selected season.
    """
    drivers = get_drivers(season)

    if drivers.empty:
        return []

    if "TeamName" not in drivers.columns:
        return []

    constructors = (
        drivers["TeamName"]
        .dropna()
        .unique()
        .tolist()
    )

    return sorted(constructors)


# ---------------------------------------------------------
# DRIVER STANDINGS
# ---------------------------------------------------------

@st.cache_data(ttl=3600)
def get_driver_standings(season):
    """
    Builds approximate current/final driver standings
    using the latest completed race available.
    """
    schedule = get_races(season)

    if schedule.empty:
        return pd.DataFrame()

    completed_results = []

    for _, event in schedule.iterrows():

        round_number = event.get("RoundNumber")

        if pd.isna(round_number) or int(round_number) == 0:
            continue

        try:
            results = get_race_results(
                season,
                int(round_number)
            )

            if not results.empty:
                completed_results.append(results)

        except Exception:
            continue

    if not completed_results:
        return pd.DataFrame()

    latest_results = completed_results[-1]

    return latest_results.copy()


# ---------------------------------------------------------
# CONSTRUCTOR STANDINGS
# ---------------------------------------------------------

@st.cache_data(ttl=3600)
def get_constructor_standings(season):
    """
    Calculates constructor points from available
    race results in the selected season.
    """
    schedule = get_races(season)

    if schedule.empty:
        return pd.DataFrame()

    constructor_points = {}

    for _, event in schedule.iterrows():

        round_number = event.get("RoundNumber")

        if pd.isna(round_number) or int(round_number) == 0:
            continue

        try:
            results = get_race_results(
                season,
                int(round_number)
            )

            if results.empty:
                continue

            if (
                "TeamName" not in results.columns
                or "Points" not in results.columns
            ):
                continue

            team_points = (
                results.groupby("TeamName")["Points"]
                .sum()
            )

            for team, points in team_points.items():

                constructor_points[team] = (
                    constructor_points.get(team, 0)
                    + float(points)
                )

        except Exception:
            continue

    if not constructor_points:
        return pd.DataFrame()

    standings = pd.DataFrame(
        constructor_points.items(),
        columns=[
            "Constructor",
            "Points"
        ]
    )

    standings = standings.sort_values(
        "Points",
        ascending=False
    ).reset_index(drop=True)

    standings["Position"] = (
        standings.index + 1
    )

    return standings[
        [
            "Position",
            "Constructor",
            "Points"
        ]
    ]
# ---------------------------------------------------------
# SEASON ANALYTICS
# ---------------------------------------------------------

@st.cache_data(ttl=3600)
def get_season_analytics(season):
    """
    Builds season-level championship analytics from
    all available completed race results.

    Returns driver standings, constructor standings,
    season KPIs, wins and podium counts.
    """
    schedule = get_races(season)

    if schedule.empty:
        return {
            "driver_standings": pd.DataFrame(),
            "constructor_standings": pd.DataFrame(),
            "completed_races": 0,
            "total_races": 0,
        }

    race_results = []
    completed_races = 0

    for _, event in schedule.iterrows():

        round_number = event.get("RoundNumber")

        if pd.isna(round_number) or int(round_number) == 0:
            continue

        try:
            results = get_race_results(
                season,
                int(round_number)
            )

            if results.empty:
                continue

            results = results.copy()
            results["RoundNumber"] = int(round_number)
            results["EventName"] = event.get(
                "EventName",
                f"Round {round_number}"
            )

            race_results.append(results)
            completed_races += 1

        except Exception:
            continue

    if not race_results:
        return {
            "driver_standings": pd.DataFrame(),
            "constructor_standings": pd.DataFrame(),
            "completed_races": 0,
            "total_races": len(schedule),
        }

    all_results = pd.concat(
        race_results,
        ignore_index=True
    )

    # -----------------------------------------------------
    # DRIVER STANDINGS
    # -----------------------------------------------------

    driver_standings = pd.DataFrame()

    required_driver_columns = {
        "Abbreviation",
        "FullName",
        "TeamName",
        "Points"
    }

    if required_driver_columns.issubset(
        all_results.columns
    ):

        driver_standings = (
            all_results
            .groupby(
                [
                    "Abbreviation",
                    "FullName",
                    "TeamName"
                ],
                as_index=False
            )
            .agg(
                Points=("Points", "sum")
            )
        )

        # Count race wins
        if "Position" in all_results.columns:

            wins = (
                all_results[
                    all_results["Position"] == 1
                ]
                .groupby("Abbreviation")
                .size()
            )

            podiums = (
                all_results[
                    all_results["Position"].isin(
                        [1, 2, 3]
                    )
                ]
                .groupby("Abbreviation")
                .size()
            )

            driver_standings["Wins"] = (
                driver_standings["Abbreviation"]
                .map(wins)
                .fillna(0)
                .astype(int)
            )

            driver_standings["Podiums"] = (
                driver_standings["Abbreviation"]
                .map(podiums)
                .fillna(0)
                .astype(int)
            )

        else:
            driver_standings["Wins"] = 0
            driver_standings["Podiums"] = 0

        driver_standings = (
            driver_standings
            .sort_values(
                ["Points", "Wins"],
                ascending=False
            )
            .reset_index(drop=True)
        )

        driver_standings.insert(
            0,
            "Position",
            range(
                1,
                len(driver_standings) + 1
            )
        )

    # -----------------------------------------------------
    # CONSTRUCTOR STANDINGS
    # -----------------------------------------------------

    constructor_standings = pd.DataFrame()

    if (
        "TeamName" in all_results.columns
        and "Points" in all_results.columns
    ):

        constructor_standings = (
            all_results
            .groupby(
                "TeamName",
                as_index=False
            )
            .agg(
                Points=("Points", "sum")
            )
            .sort_values(
                "Points",
                ascending=False
            )
            .reset_index(drop=True)
        )

        constructor_standings.insert(
            0,
            "Position",
            range(
                1,
                len(constructor_standings) + 1
            )
        )

        constructor_standings = (
            constructor_standings.rename(
                columns={
                    "TeamName": "Constructor"
                }
            )
        )

    return {
        "driver_standings": driver_standings,
        "constructor_standings": constructor_standings,
        "completed_races": completed_races,
        "total_races": len(schedule),
    }
# ---------------------------------------------------------
# CIRCUIT / RACE ANALYTICS
# ---------------------------------------------------------

@st.cache_data(ttl=3600)
def get_race_analytics(season, round_number):
    """
    Builds detailed race intelligence for a selected
    Grand Prix.

    Includes race results, podium, grid vs finish,
    position gains/losses and constructor performance.
    """

    results = get_race_results(
        season,
        round_number
    )

    if results.empty:
        return {
            "results": pd.DataFrame(),
            "podium": pd.DataFrame(),
            "constructor_performance": pd.DataFrame(),
        }

    results = results.copy()

    # Convert important columns to numeric values
    for column in [
        "Position",
        "GridPosition",
        "Points"
    ]:
        if column in results.columns:
            results[column] = pd.to_numeric(
                results[column],
                errors="coerce"
            )

    # -----------------------------------------------------
    # POSITION GAIN / LOSS
    # Positive number = gained positions
    # Negative number = lost positions
    # -----------------------------------------------------

    if (
        "GridPosition" in results.columns
        and "Position" in results.columns
    ):

        results["PositionChange"] = (
            results["GridPosition"]
            - results["Position"]
        )

    else:
        results["PositionChange"] = 0

    # -----------------------------------------------------
    # PODIUM
    # -----------------------------------------------------

    if "Position" in results.columns:

        podium = (
            results[
                results["Position"].isin(
                    [1, 2, 3]
                )
            ]
            .sort_values("Position")
            .copy()
        )

    else:
        podium = pd.DataFrame()

    # -----------------------------------------------------
    # CONSTRUCTOR PERFORMANCE
    # -----------------------------------------------------

    constructor_performance = pd.DataFrame()

    if (
        "TeamName" in results.columns
        and "Points" in results.columns
    ):

        constructor_performance = (
            results
            .groupby(
                "TeamName",
                as_index=False
            )
            .agg(
                Points=("Points", "sum")
            )
            .sort_values(
                "Points",
                ascending=False
            )
            .reset_index(drop=True)
        )

    return {
        "results": results,
        "podium": podium,
        "constructor_performance": constructor_performance,
    }
# ---------------------------------------------------------
# DRIVER ANALYTICS
# ---------------------------------------------------------

@st.cache_data(ttl=3600)
def get_driver_analytics(season):
    """
    Builds detailed season-long driver analytics from
    all available completed race results.

    Includes:
    - Championship position
    - Championship points
    - Wins
    - Podiums
    - DNFs / non-finishes
    - Average grid position
    - Average finishing position
    - Average position gain / loss
    - Race-by-race performance
    - Cumulative points progression
    - Recent form
    """

    schedule = get_races(season)

    if schedule.empty:
        return {
            "driver_summary": pd.DataFrame(),
            "race_by_race": pd.DataFrame(),
        }

    race_frames = []

    for _, event in schedule.iterrows():

        round_number = event.get("RoundNumber")

        if pd.isna(round_number) or int(round_number) == 0:
            continue

        try:
            results = get_race_results(
                season,
                int(round_number)
            )

            if results.empty:
                continue

            results = results.copy()

            results["RoundNumber"] = int(round_number)

            results["EventName"] = event.get(
                "EventName",
                f"Round {round_number}"
            )

            race_frames.append(results)

        except Exception:
            continue

    if not race_frames:
        return {
            "driver_summary": pd.DataFrame(),
            "race_by_race": pd.DataFrame(),
        }

    all_results = pd.concat(
        race_frames,
        ignore_index=True
    )

    # -----------------------------------------------------
    # CLEAN NUMERIC COLUMNS
    # -----------------------------------------------------

    for column in [
        "Position",
        "GridPosition",
        "Points"
    ]:
        if column in all_results.columns:

            all_results[column] = pd.to_numeric(
                all_results[column],
                errors="coerce"
            )

    # -----------------------------------------------------
    # POSITION GAIN / LOSS
    # Positive = positions gained
    # Negative = positions lost
    # -----------------------------------------------------

    if (
        "GridPosition" in all_results.columns
        and "Position" in all_results.columns
    ):

        all_results["PositionChange"] = (
            all_results["GridPosition"]
            - all_results["Position"]
        )

    else:

        all_results["PositionChange"] = 0

    # -----------------------------------------------------
    # DNF / NON-FINISH DETECTION
    # -----------------------------------------------------

    if "Status" in all_results.columns:

        finished_statuses = [
            "Finished",
            "+1 Lap",
            "+2 Laps",
            "+3 Laps",
            "+4 Laps",
            "+5 Laps",
            "+6 Laps",
        ]

        all_results["DNF"] = (
            ~all_results["Status"].isin(
                finished_statuses
            )
        )

    else:

        all_results["DNF"] = False

    # -----------------------------------------------------
    # DRIVER SUMMARY
    # -----------------------------------------------------

    driver_summaries = []

    if "Abbreviation" not in all_results.columns:

        return {
            "driver_summary": pd.DataFrame(),
            "race_by_race": all_results,
        }

    for abbreviation, driver_results in all_results.groupby(
        "Abbreviation"
    ):

        driver_results = (
            driver_results
            .sort_values("RoundNumber")
            .copy()
        )

        full_name = (
            driver_results["FullName"]
            .dropna()
            .iloc[-1]
            if "FullName" in driver_results.columns
            and not driver_results["FullName"].dropna().empty
            else abbreviation
        )

        team_name = (
            driver_results["TeamName"]
            .dropna()
            .iloc[-1]
            if "TeamName" in driver_results.columns
            and not driver_results["TeamName"].dropna().empty
            else "N/A"
        )

        points = (
            driver_results["Points"].sum()
            if "Points" in driver_results.columns
            else 0
        )

        wins = (
            int(
                (
                    driver_results["Position"] == 1
                ).sum()
            )
            if "Position" in driver_results.columns
            else 0
        )

        podiums = (
            int(
                driver_results[
                    "Position"
                ].isin([1, 2, 3]).sum()
            )
            if "Position" in driver_results.columns
            else 0
        )

        dnfs = (
            int(driver_results["DNF"].sum())
            if "DNF" in driver_results.columns
            else 0
        )

        average_grid = (
            driver_results["GridPosition"].mean()
            if "GridPosition" in driver_results.columns
            else None
        )

        average_finish = (
            driver_results["Position"].mean()
            if "Position" in driver_results.columns
            else None
        )

        average_position_change = (
            driver_results["PositionChange"].mean()
            if "PositionChange" in driver_results.columns
            else None
        )

        driver_summaries.append(
            {
                "Abbreviation": abbreviation,
                "FullName": full_name,
                "TeamName": team_name,
                "Points": float(points),
                "Wins": wins,
                "Podiums": podiums,
                "DNFs": dnfs,
                "AverageGrid": average_grid,
                "AverageFinish": average_finish,
                "AveragePositionChange":
                    average_position_change,
            }
        )

    driver_summary = pd.DataFrame(
        driver_summaries
    )

    if not driver_summary.empty:

        driver_summary = (
            driver_summary
            .sort_values(
                ["Points", "Wins"],
                ascending=False
            )
            .reset_index(drop=True)
        )

        driver_summary.insert(
            0,
            "ChampionshipPosition",
            range(
                1,
                len(driver_summary) + 1
            )
        )

    # -----------------------------------------------------
    # CUMULATIVE POINTS PROGRESSION
    # -----------------------------------------------------

    if "Points" in all_results.columns:

        all_results = (
            all_results
            .sort_values(
                [
                    "Abbreviation",
                    "RoundNumber"
                ]
            )
            .copy()
        )

        all_results["CumulativePoints"] = (
            all_results
            .groupby(
                "Abbreviation"
            )["Points"]
            .cumsum()
        )

    return {
        "driver_summary": driver_summary,
        "race_by_race": all_results,
    }
# ---------------------------------------------------------
# CONSTRUCTOR ANALYTICS
# ---------------------------------------------------------

@st.cache_data(ttl=3600)
def get_constructor_analytics(season):
    """
    Builds detailed season-long constructor analytics from
    all available completed race results.

    Includes:
    - Constructor championship position
    - Championship points
    - Wins
    - Podiums
    - Driver points contribution
    - Constructor points progression
    - Grid vs finishing performance
    - Race-by-race team performance
    - Recent form
    """

    schedule = get_races(season)

    if schedule.empty:
        return {
            "constructor_summary": pd.DataFrame(),
            "driver_contributions": pd.DataFrame(),
            "race_by_race": pd.DataFrame(),
        }

    race_frames = []

    # -----------------------------------------------------
    # COLLECT ALL COMPLETED RACE RESULTS
    # -----------------------------------------------------

    for _, event in schedule.iterrows():

        round_number = event.get("RoundNumber")

        if pd.isna(round_number) or int(round_number) == 0:
            continue

        try:
            results = get_race_results(
                season,
                int(round_number)
            )

            if results.empty:
                continue

            results = results.copy()

            results["RoundNumber"] = int(
                round_number
            )

            results["EventName"] = event.get(
                "EventName",
                f"Round {round_number}"
            )

            race_frames.append(results)

        except Exception:
            continue

    if not race_frames:
        return {
            "constructor_summary": pd.DataFrame(),
            "driver_contributions": pd.DataFrame(),
            "race_by_race": pd.DataFrame(),
        }

    all_results = pd.concat(
        race_frames,
        ignore_index=True
    )

    # -----------------------------------------------------
    # CLEAN NUMERIC COLUMNS
    # -----------------------------------------------------

    for column in [
        "Position",
        "GridPosition",
        "Points",
    ]:

        if column in all_results.columns:

            all_results[column] = pd.to_numeric(
                all_results[column],
                errors="coerce"
            )

    if "TeamName" not in all_results.columns:

        return {
            "constructor_summary": pd.DataFrame(),
            "driver_contributions": pd.DataFrame(),
            "race_by_race": pd.DataFrame(),
        }

    # -----------------------------------------------------
    # CONSTRUCTOR SUMMARY
    # -----------------------------------------------------

    constructor_summaries = []

    for team_name, team_results in all_results.groupby(
        "TeamName"
    ):

        team_results = team_results.copy()

        points = (
            team_results["Points"].sum()
            if "Points" in team_results.columns
            else 0
        )

        wins = (
            int(
                (
                    team_results["Position"] == 1
                ).sum()
            )
            if "Position" in team_results.columns
            else 0
        )

        podiums = (
            int(
                team_results[
                    "Position"
                ].isin([1, 2, 3]).sum()
            )
            if "Position" in team_results.columns
            else 0
        )

        average_grid = (
            team_results["GridPosition"].mean()
            if "GridPosition" in team_results.columns
            else None
        )

        average_finish = (
            team_results["Position"].mean()
            if "Position" in team_results.columns
            else None
        )

        constructor_summaries.append(
            {
                "Constructor": team_name,
                "Points": float(points),
                "Wins": wins,
                "Podiums": podiums,
                "AverageGrid": average_grid,
                "AverageFinish": average_finish,
            }
        )

    constructor_summary = pd.DataFrame(
        constructor_summaries
    )

    if not constructor_summary.empty:

        constructor_summary = (
            constructor_summary
            .sort_values(
                ["Points", "Wins"],
                ascending=False
            )
            .reset_index(drop=True)
        )

        constructor_summary.insert(
            0,
            "ChampionshipPosition",
            range(
                1,
                len(constructor_summary) + 1
            )
        )

    # -----------------------------------------------------
    # DRIVER POINTS CONTRIBUTION
    # -----------------------------------------------------

    driver_contributions = pd.DataFrame()

    required_driver_columns = {
        "TeamName",
        "Abbreviation",
        "FullName",
        "Points",
    }

    if required_driver_columns.issubset(
        all_results.columns
    ):

        driver_contributions = (
            all_results
            .groupby(
                [
                    "TeamName",
                    "Abbreviation",
                    "FullName",
                ],
                as_index=False
            )
            .agg(
                Points=("Points", "sum")
            )
        )

        team_totals = (
            driver_contributions
            .groupby("TeamName")["Points"]
            .transform("sum")
        )

        driver_contributions[
            "ContributionPercent"
        ] = (
            driver_contributions["Points"]
            .div(
                team_totals.replace(0, pd.NA)
            )
            .mul(100)
            .fillna(0)
        )

        driver_contributions = (
            driver_contributions
            .sort_values(
                [
                    "TeamName",
                    "Points",
                ],
                ascending=[
                    True,
                    False,
                ]
            )
            .reset_index(drop=True)
        )

    # -----------------------------------------------------
    # RACE-BY-RACE CONSTRUCTOR PERFORMANCE
    # -----------------------------------------------------

    aggregation = {
        "Points": ("Points", "sum")
    }

    if "GridPosition" in all_results.columns:
        aggregation["AverageGrid"] = (
            "GridPosition",
            "mean"
        )

    if "Position" in all_results.columns:
        aggregation["AverageFinish"] = (
            "Position",
            "mean"
        )

    race_by_race = (
        all_results
        .groupby(
            [
                "TeamName",
                "RoundNumber",
                "EventName",
            ],
            as_index=False
        )
        .agg(**aggregation)
        .sort_values(
            [
                "TeamName",
                "RoundNumber",
            ]
        )
        .reset_index(drop=True)
    )

    # -----------------------------------------------------
    # CUMULATIVE CONSTRUCTOR POINTS
    # -----------------------------------------------------

    if (
        not race_by_race.empty
        and "Points" in race_by_race.columns
    ):

        race_by_race[
            "CumulativePoints"
        ] = (
            race_by_race
            .groupby(
                "TeamName"
            )["Points"]
            .cumsum()
        )

    return {
        "constructor_summary": constructor_summary,
        "driver_contributions": driver_contributions,
        "race_by_race": race_by_race,
    }
# ---------------------------------------------------------
# RACE IQ INTELLIGENCE ENGINE
# ---------------------------------------------------------

@st.cache_data(ttl=3600)
def get_race_iq_insights(
    season,
    section,
    selected_entity=None,
    round_number=None,
):
    """
    Generates deterministic contextual Race IQ insights
    from the analytics already calculated by the data layer.

    Supported sections:
    - SEASON
    - CIRCUIT
    - DRIVER
    - CONSTRUCTOR

    No LLM or external AI service is used.
    Every insight is derived from FastF1 race results
    and Race IQ's existing Python/Pandas analytics.
    """

    insights = []

    # -----------------------------------------------------
    # SEASON INSIGHTS
    # -----------------------------------------------------

    if section == "SEASON":

        season_data = get_season_analytics(season)

        driver_standings = season_data[
            "driver_standings"
        ]

        constructor_standings = season_data[
            "constructor_standings"
        ]

        driver_data = get_driver_analytics(season)

        driver_summary = driver_data[
            "driver_summary"
        ]

        race_by_race = driver_data[
            "race_by_race"
        ]

        # Championship leader
        if not driver_standings.empty:

            leader = driver_standings.iloc[0]

            insights.append(
                {
                    "type": "CHAMPIONSHIP",
                    "title": "Driver Championship Leader",
                    "text": (
                        f"{leader['FullName']} leads the "
                        f"{season} driver championship with "
                        f"{leader['Points']:.0f} points."
                    ),
                }
            )

        # Constructor leader
        if not constructor_standings.empty:

            leader = constructor_standings.iloc[0]

            insights.append(
                {
                    "type": "PERFORMANCE",
                    "title": "Leading Constructor",
                    "text": (
                        f"{leader['Constructor']} currently "
                        f"leads the constructor standings with "
                        f"{leader['Points']:.0f} points."
                    ),
                }
            )

        # Strongest position gainer
        if (
            not driver_summary.empty
            and "AveragePositionChange"
            in driver_summary.columns
        ):

            valid_changes = driver_summary[
                driver_summary[
                    "AveragePositionChange"
                ].notna()
            ]

            if not valid_changes.empty:

                best_mover = (
                    valid_changes
                    .sort_values(
                        "AveragePositionChange",
                        ascending=False
                    )
                    .iloc[0]
                )

                average_gain = best_mover[
                    "AveragePositionChange"
                ]

                if average_gain > 0:

                    insights.append(
                        {
                            "type": "PERFORMANCE",
                            "title": "Strongest Race Mover",
                            "text": (
                                f"{best_mover['FullName']} has "
                                f"the strongest average position "
                                f"gain this season at "
                                f"+{average_gain:.1f} positions "
                                f"per race."
                            ),
                        }
                    )

        # Points-finishing consistency
        if (
            not race_by_race.empty
            and "Points" in race_by_race.columns
            and "Abbreviation"
            in race_by_race.columns
        ):

            consistency = (
                race_by_race
                .groupby("Abbreviation")
                .agg(
                    Races=("Points", "size"),
                    PointsFinishes=(
                        "Points",
                        lambda values:
                        (values > 0).sum()
                    ),
                )
                .reset_index()
            )

            consistency[
                "PointsFinishPercent"
            ] = (
                consistency["PointsFinishes"]
                / consistency["Races"]
                * 100
            )

            if not consistency.empty:

                most_consistent = (
                    consistency
                    .sort_values(
                        "PointsFinishPercent",
                        ascending=False
                    )
                    .iloc[0]
                )

                driver_code = most_consistent[
                    "Abbreviation"
                ]

                driver_match = driver_summary[
                    driver_summary[
                        "Abbreviation"
                    ] == driver_code
                ]

                if not driver_match.empty:

                    driver_name = (
                        driver_match.iloc[0][
                            "FullName"
                        ]
                    )

                    insights.append(
                        {
                            "type": "CONSISTENCY",
                            "title": "Points-Finish Consistency",
                            "text": (
                                f"{driver_name} has scored "
                                f"points in "
                                f"{most_consistent['PointsFinishPercent']:.0f}% "
                                f"of their recorded races this season."
                            ),
                        }
                    )

    # -----------------------------------------------------
    # CIRCUIT INSIGHTS
    # -----------------------------------------------------

    elif section == "CIRCUIT":

        if round_number is None:
            return insights

        race_data = get_race_analytics(
            season,
            round_number
        )

        results = race_data["results"]

        constructor_performance = race_data[
            "constructor_performance"
        ]

        if results.empty:
            return insights

        # Race winner
        if "Position" in results.columns:

            winner = results[
                results["Position"] == 1
            ]

            if not winner.empty:

                winner = winner.iloc[0]

                insights.append(
                    {
                        "type": "PERFORMANCE",
                        "title": "Race Winner",
                        "text": (
                            f"{winner.get('FullName', 'The race winner')} "
                            f"converted the race into victory"
                            + (
                                f" for {winner.get('TeamName')}."
                                if winner.get("TeamName")
                                else "."
                            )
                        ),
                    }
                )

        # Biggest position gainer
        if "PositionChange" in results.columns:

            valid_changes = results[
                results["PositionChange"].notna()
            ]

            if not valid_changes.empty:

                biggest_mover = (
                    valid_changes
                    .sort_values(
                        "PositionChange",
                        ascending=False
                    )
                    .iloc[0]
                )

                positions_gained = biggest_mover[
                    "PositionChange"
                ]

                if positions_gained > 0:

                    insights.append(
                        {
                            "type": "PERFORMANCE",
                            "title": "Biggest Race Mover",
                            "text": (
                                f"{biggest_mover.get('FullName', 'A driver')} "
                                f"gained {positions_gained:.0f} "
                                f"positions from grid to finish."
                            ),
                        }
                    )

        # Largest position loss
        if "PositionChange" in results.columns:

            valid_changes = results[
                results["PositionChange"].notna()
            ]

            if not valid_changes.empty:

                biggest_loss = (
                    valid_changes
                    .sort_values(
                        "PositionChange",
                        ascending=True
                    )
                    .iloc[0]
                )

                positions_lost = biggest_loss[
                    "PositionChange"
                ]

                if positions_lost < 0:

                    insights.append(
                        {
                            "type": "CONVERSION ALERT",
                            "title": "Largest Position Loss",
                            "text": (
                                f"{biggest_loss.get('FullName', 'A driver')} "
                                f"finished {abs(positions_lost):.0f} "
                                f"positions lower than their "
                                f"starting grid position."
                            ),
                        }
                    )

        # Highest-scoring constructor
        if not constructor_performance.empty:

            best_team = (
                constructor_performance
                .sort_values(
                    "Points",
                    ascending=False
                )
                .iloc[0]
            )

            insights.append(
                {
                    "type": "TEAM PERFORMANCE",
                    "title": "Top Constructor",
                    "text": (
                        f"{best_team['TeamName']} scored "
                        f"the most constructor points in "
                        f"this race with "
                        f"{best_team['Points']:.0f} points."
                    ),
                }
            )

    # -----------------------------------------------------
    # DRIVER INSIGHTS
    # -----------------------------------------------------

    elif section == "DRIVER":

        if selected_entity is None:
            return insights

        driver_data = get_driver_analytics(season)

        driver_summary = driver_data[
            "driver_summary"
        ]

        race_by_race = driver_data[
            "race_by_race"
        ]

        selected_summary = driver_summary[
            driver_summary["FullName"]
            == selected_entity
        ]

        if selected_summary.empty:
            return insights

        selected_summary = selected_summary.iloc[0]

        abbreviation = selected_summary[
            "Abbreviation"
        ]

        driver_races = race_by_race[
            race_by_race["Abbreviation"]
            == abbreviation
        ].copy()

        driver_races = driver_races.sort_values(
            "RoundNumber"
        )

        # Qualifying-to-race conversion
        average_change = selected_summary[
            "AveragePositionChange"
        ]

        if pd.notna(average_change):

            if average_change > 0.5:

                text = (
                    f"{selected_entity} gains an average "
                    f"of {average_change:.1f} positions "
                    f"from grid to finish."
                )

                insight_type = "PERFORMANCE"

            elif average_change < -0.5:

                text = (
                    f"{selected_entity} finishes an average "
                    f"of {abs(average_change):.1f} positions "
                    f"lower than their starting grid position."
                )

                insight_type = "CONVERSION ALERT"

            else:

                text = (
                    f"{selected_entity}'s average finishing "
                    f"position is broadly aligned with their "
                    f"average starting position."
                )

                insight_type = "CONSISTENCY"

            insights.append(
                {
                    "type": insight_type,
                    "title": "Qualifying-to-Race Conversion",
                    "text": text,
                }
            )

        # Points-finishing consistency
        if (
            not driver_races.empty
            and "Points" in driver_races.columns
        ):

            points_finishes = (
                driver_races["Points"] > 0
            ).sum()

            total_races = len(driver_races)

            if total_races > 0:

                points_percentage = (
                    points_finishes
                    / total_races
                    * 100
                )

                insights.append(
                    {
                        "type": "CONSISTENCY",
                        "title": "Points-Finish Rate",
                        "text": (
                            f"{selected_entity} has scored "
                            f"points in {points_percentage:.0f}% "
                            f"of their recorded races this season."
                        ),
                    }
                )

        # Recent momentum
        if (
            len(driver_races) >= 4
            and "Points" in driver_races.columns
        ):

            recent_races = driver_races.tail(3)

            earlier_races = driver_races.iloc[:-3]

            if not earlier_races.empty:

                recent_average = (
                    recent_races["Points"].mean()
                )

                earlier_average = (
                    earlier_races["Points"].mean()
                )

                if recent_average > earlier_average:

                    momentum_text = (
                        f"{selected_entity}'s recent form is "
                        f"improving: {recent_average:.1f} points "
                        f"per race across the last three races "
                        f"versus {earlier_average:.1f} earlier "
                        f"in the season."
                    )

                    momentum_type = "MOMENTUM"

                elif recent_average < earlier_average:

                    momentum_text = (
                        f"{selected_entity}'s recent scoring rate "
                        f"has declined to {recent_average:.1f} "
                        f"points per race across the last three "
                        f"races, compared with "
                        f"{earlier_average:.1f} earlier in "
                        f"the season."
                    )

                    momentum_type = "FORM ALERT"

                else:

                    momentum_text = (
                        f"{selected_entity}'s recent points-per-race "
                        f"rate is stable compared with their "
                        f"earlier season performance."
                    )

                    momentum_type = "CONSISTENCY"

                insights.append(
                    {
                        "type": momentum_type,
                        "title": "Recent Momentum",
                        "text": momentum_text,
                    }
                )

    # -----------------------------------------------------
    # CONSTRUCTOR INSIGHTS
    # -----------------------------------------------------

    elif section == "CONSTRUCTOR":

        if selected_entity is None:
            return insights

        constructor_data = get_constructor_analytics(
            season
        )

        constructor_summary = constructor_data[
            "constructor_summary"
        ]

        driver_contributions = constructor_data[
            "driver_contributions"
        ]

        race_by_race = constructor_data[
            "race_by_race"
        ]

        selected_summary = constructor_summary[
            constructor_summary["Constructor"]
            == selected_entity
        ]

        if selected_summary.empty:
            return insights

        # Driver contribution
        team_drivers = driver_contributions[
            driver_contributions["TeamName"]
            == selected_entity
        ].copy()

        if not team_drivers.empty:

            top_driver = (
                team_drivers
                .sort_values(
                    "Points",
                    ascending=False
                )
                .iloc[0]
            )

            contribution = top_driver[
                "ContributionPercent"
            ]

            insights.append(
                {
                    "type": "TEAM PERFORMANCE",
                    "title": "Top Points Contributor",
                    "text": (
                        f"{top_driver['FullName']} is "
                        f"{selected_entity}'s leading points "
                        f"contributor with "
                        f"{contribution:.0f}% of the team's "
                        f"recorded championship points."
                    ),
                }
            )

            if (
                len(team_drivers) >= 2
                and contribution >= 65
            ):

                insights.append(
                    {
                        "type": "CONTRIBUTION ALERT",
                        "title": "Driver Contribution Imbalance",
                        "text": (
                            f"{selected_entity}'s points are "
                            f"heavily weighted toward "
                            f"{top_driver['FullName']}, who has "
                            f"contributed {contribution:.0f}% "
                            f"of the team's total."
                        ),
                    }
                )

        # Constructor momentum
        team_races = race_by_race[
            race_by_race["TeamName"]
            == selected_entity
        ].copy()

        team_races = team_races.sort_values(
            "RoundNumber"
        )

        if (
            len(team_races) >= 4
            and "Points" in team_races.columns
        ):

            recent_races = team_races.tail(3)

            earlier_races = team_races.iloc[:-3]

            if not earlier_races.empty:

                recent_average = (
                    recent_races["Points"].mean()
                )

                earlier_average = (
                    earlier_races["Points"].mean()
                )

                if recent_average > earlier_average:

                    momentum_text = (
                        f"{selected_entity}'s recent momentum "
                        f"is positive, averaging "
                        f"{recent_average:.1f} points per race "
                        f"across the last three races versus "
                        f"{earlier_average:.1f} earlier in "
                        f"the season."
                    )

                    momentum_type = "MOMENTUM"

                elif recent_average < earlier_average:

                    momentum_text = (
                        f"{selected_entity}'s recent scoring "
                        f"rate has declined to "
                        f"{recent_average:.1f} points per race "
                        f"across the last three races, compared "
                        f"with {earlier_average:.1f} earlier "
                        f"in the season."
                    )

                    momentum_type = "FORM ALERT"

                else:

                    momentum_text = (
                        f"{selected_entity}'s recent "
                        f"points-per-race performance is stable "
                        f"relative to its earlier season form."
                    )

                    momentum_type = "CONSISTENCY"

                insights.append(
                    {
                        "type": momentum_type,
                        "title": "Team Momentum",
                        "text": momentum_text,
                    }
                )

        # Grid-to-finish conversion
        if not selected_summary.empty:

            selected_summary = (
                selected_summary.iloc[0]
            )

            average_grid = selected_summary[
                "AverageGrid"
            ]

            average_finish = selected_summary[
                "AverageFinish"
            ]

            if (
                pd.notna(average_grid)
                and pd.notna(average_finish)
            ):

                conversion = (
                    average_grid
                    - average_finish
                )

                if conversion > 0.5:

                    conversion_text = (
                        f"{selected_entity} improves by an "
                        f"average of {conversion:.1f} positions "
                        f"from grid to finish."
                    )

                    conversion_type = "PERFORMANCE"

                elif conversion < -0.5:

                    conversion_text = (
                        f"{selected_entity} finishes an average "
                        f"of {abs(conversion):.1f} positions "
                        f"lower than its starting grid "
                        f"performance."
                    )

                    conversion_type = "CONVERSION ALERT"

                else:

                    conversion_text = (
                        f"{selected_entity}'s average race "
                        f"finishing performance is closely "
                        f"aligned with its qualifying position."
                    )

                    conversion_type = "CONSISTENCY"

                insights.append(
                    {
                        "type": conversion_type,
                        "title": "Qualifying-to-Race Conversion",
                        "text": conversion_text,
                    }
                )

    return insights