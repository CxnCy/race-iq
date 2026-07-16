import os

import streamlit as st
import plotly.express as px

from f1_data import (
    get_available_seasons,
    get_races,
    get_circuits,
    get_drivers,
    get_constructors,
    get_season_analytics,
    get_race_analytics,
    get_driver_analytics,
    get_constructor_analytics,
    get_race_iq_insights,
)

st.set_page_config(
    page_title="Race IQ",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------
# RACE IQ — GLOBAL STYLING
# ---------------------------------------------------------

st.markdown(
    """
    <style>

    /* Main application */
    .stApp {
        background:
            radial-gradient(circle at 85% 10%, rgba(255, 0, 0, 0.10), transparent 25%),
            linear-gradient(135deg, #050505 0%, #0a0a0a 50%, #000000 100%);
        color: #ffffff;
    }

    /* Remove Streamlit header decoration */
    [data-testid="stHeader"] {
        background: transparent;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #050505;
        border-right: 1px solid #262626;
    }

    /* Main content width */
    .block-container {
        max-width: 1500px;
        padding-top: 3rem;
        padding-bottom: 3rem;
    }

    /* Race IQ logo */
    .race-logo {
        font-size: 64px;
        font-weight: 900;
        font-style: italic;
        letter-spacing: -4px;
        line-height: 1;
        margin-bottom: 12px;
    }

    .race-logo span {
        color: #ff1010;
    }

    /* Hero eyebrow */
    .eyebrow {
        color: #ff1010;
        font-size: 13px;
        font-weight: 800;
        letter-spacing: 4px;
        text-transform: uppercase;
        margin-bottom: 18px;
    }

    /* Hero subtitle */
    .hero-text {
        color: #b5b5b5;
        font-size: 20px;
        max-width: 650px;
        line-height: 1.7;
    }

    /* Red racing line */
    .racing-line {
        width: 90px;
        height: 5px;
        background: #ff1010;
        margin-top: 28px;
        margin-bottom: 45px;
        transform: skewX(-25deg);
        box-shadow: 0 0 20px rgba(255, 16, 16, 0.7);
    }

    /* Navigation cards */
    .iq-card {
        background: linear-gradient(145deg, #111111, #070707);
        border: 1px solid #292929;
        border-top: 3px solid #ff1010;
        padding: 28px;
        border-radius: 4px;
        min-height: 150px;
        transition: 0.25s ease;
        margin-bottom: 15px;
    }

    .iq-card:hover {
        transform: translateY(-5px);
        border-color: #ff1010;
        box-shadow: 0 10px 35px rgba(255, 0, 0, 0.18);
    }

    .iq-number {
        color: #ff1010;
        font-size: 13px;
        font-weight: 800;
        letter-spacing: 2px;
    }

    .iq-title {
        color: #ffffff;
        font-size: 24px;
        font-weight: 800;
        margin-top: 12px;
    }

    .iq-description {
        color: #888888;
        font-size: 14px;
        margin-top: 8px;
    }

    /* Sidebar brand */
    .sidebar-brand {
        font-size: 27px;
        font-weight: 900;
        font-style: italic;
        margin-bottom: 5px;
    }

    .sidebar-brand span {
        color: #ff1010;
    }

    .sidebar-subtitle {
        color: #777777;
        font-size: 11px;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 30px;
    }

    /* Footer/status */
    .status {
        border-left: 3px solid #ff1010;
        background: #0c0c0c;
        padding: 15px 20px;
        color: #aaaaaa;
        margin-top: 35px;
        font-size: 13px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------

with st.sidebar:

    st.markdown(
        """
        <div class="sidebar-brand">
            RACE <span>IQ</span>
        </div>

        <div class="sidebar-subtitle">
            Motorsport Intelligence
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### SERIES")

    series = st.selectbox(
        "Select Series",
        ["Formula 1"],
        label_visibility="collapsed",
    )
    st.markdown("### SEASON")

    seasons = get_available_seasons()

    selected_season = st.selectbox(
        "Select Season",
        seasons,
        label_visibility="collapsed",
    )
    st.markdown("---")
    selected_section = st.radio(
    "Select Dashboard",
    ["SEASON", "CIRCUIT", "DRIVER", "CONSTRUCTOR"],
    label_visibility="collapsed",
)
st.markdown("---")

st.caption("RACE IQ // MVP")


# ---------------------------------------------------------
# HERO
# ---------------------------------------------------------

st.markdown(
    """
    <div class="eyebrow">
        Motorsport Performance Intelligence
    </div>

    <div class="race-logo">
        RACE <span>IQ</span>
    </div>

    <div class="hero-text">
        Data-driven race intelligence built for speed.
        Explore seasons, circuits, drivers and constructors
        through interactive motorsport analytics.
    </div>

    <div class="racing-line"></div>
    """,
    unsafe_allow_html=True,
)
# ---------------------------------------------------------
# STATUS
# ---------------------------------------------------------

# ---------------------------------------------------------
# F1 DATA ENGINE
# ---------------------------------------------------------

with st.spinner(f"Loading {selected_season} Formula 1 data..."):
    races = get_races(selected_season)
    drivers = get_drivers(selected_season)
    constructors = get_constructors(selected_season)
# ---------------------------------------------------------
# STEP 3 — REACTIVE DASHBOARD SHELL
# ---------------------------------------------------------

st.markdown("---")

if selected_section == "SEASON":

    st.markdown(f"## SEASON // {selected_season}")
    st.caption(
        "Championship command centre — standings, wins, podiums "
        "and season performance."
    )

    with st.spinner(
        f"Building {selected_season} championship analytics..."
    ):
        season_data = get_season_analytics(
            selected_season
        )

    driver_standings = season_data[
        "driver_standings"
    ]

    constructor_standings = season_data[
        "constructor_standings"
    ]

    completed_races = season_data[
        "completed_races"
    ]

    total_races = season_data[
        "total_races"
    ]

    # -----------------------------------------------------
    # SEASON KPI CARDS
    # -----------------------------------------------------

    st.markdown("### CHAMPIONSHIP OVERVIEW")

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    with kpi1:
        st.metric(
            "RACES COMPLETED",
            f"{completed_races} / {total_races}"
        )

    with kpi2:

        if not driver_standings.empty:

            championship_leader = (
                driver_standings.iloc[0][
                    "FullName"
                ]
            )

            st.metric(
                "CHAMPIONSHIP LEADER",
                championship_leader
            )

        else:
            st.metric(
                "CHAMPIONSHIP LEADER",
                "N/A"
            )

    with kpi3:

        if not constructor_standings.empty:

            constructor_leader = (
                constructor_standings.iloc[0][
                    "Constructor"
                ]
            )

            st.metric(
                "LEADING CONSTRUCTOR",
                constructor_leader
            )

        else:
            st.metric(
                "LEADING CONSTRUCTOR",
                "N/A"
            )

    with kpi4:

        if (
            not driver_standings.empty
            and "Wins" in driver_standings.columns
        ):

            most_wins = int(
                driver_standings["Wins"].max()
            )

            st.metric(
                "MOST DRIVER WINS",
                most_wins
            )

        else:
            st.metric(
                "MOST DRIVER WINS",
                0
            )

    st.markdown("---")

    # -----------------------------------------------------
    # DRIVER CHAMPIONSHIP
    # -----------------------------------------------------

    st.markdown("### DRIVER CHAMPIONSHIP")

    if not driver_standings.empty:

        driver_table = driver_standings[
            [
                "Position",
                "FullName",
                "TeamName",
                "Points",
                "Wins",
                "Podiums",
            ]
        ].copy()

        driver_table = driver_table.rename(
            columns={
                "FullName": "Driver",
                "TeamName": "Constructor",
            }
        )

        st.dataframe(
            driver_table,
            use_container_width=True,
            hide_index=True,
        )

        driver_chart = px.bar(
    driver_standings,
    x="FullName",
    y="Points",
    title=(
        f"{selected_season} Driver "
        "Championship Points"
    ),
    labels={
        "FullName": "Driver",
        "Points": "Championship Points",
    },
    color_discrete_sequence=["#FF1010"],
)

        driver_chart.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis_tickangle=-45,
            showlegend=False,
        )

        st.plotly_chart(
            driver_chart,
            use_container_width=True,
        )

    else:
        st.warning(
            "No completed race results are available "
            "for the driver championship."
        )

    st.markdown("---")

    # -----------------------------------------------------
    # CONSTRUCTOR CHAMPIONSHIP
    # -----------------------------------------------------

    st.markdown("### CONSTRUCTOR CHAMPIONSHIP")

    if not constructor_standings.empty:

        st.dataframe(
            constructor_standings,
            use_container_width=True,
            hide_index=True,
        )

        constructor_chart = px.bar(
    constructor_standings,
    x="Constructor",
    y="Points",
    color="Constructor",
    title=(
        f"{selected_season} Constructor "
        "Championship Points"
    ),
    labels={
        "Constructor": "Constructor",
        "Points": "Championship Points",
    },
    color_discrete_map={
        "Ferrari": "#E80020",
        "Mercedes": "#27F4D2",
        "Red Bull Racing": "#3671C6",
        "McLaren": "#FF8000",
        "Aston Martin": "#229971",
        "Alpine": "#FF87BC",
        "Williams": "#64C4FF",
        "Haas F1 Team": "#B6BABD",
        "RB": "#6692FF",
        "Racing Bulls": "#6692FF",
        "Kick Sauber": "#52E252",
        "Sauber": "#52E252",
        "Audi": "#F50537",
        "Cadillac": "#FFFFFF",
    },
)

        constructor_chart.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis_tickangle=-35,
            showlegend=False,
        )

        st.plotly_chart(
            constructor_chart,
            use_container_width=True,
        )

    else:
        st.warning(
            "No completed race results are available "
            "for the constructor championship."
        )
            # -----------------------------------------------------
    # RACE IQ INSIGHTS
    # -----------------------------------------------------

    st.markdown("---")
    st.markdown("### 🧠 RACE IQ INSIGHTS")

    season_insights = get_race_iq_insights(
        selected_season,
        "SEASON",
    )

    if season_insights:

        for insight in season_insights:

            st.markdown(
                f"**{insight['type']} // "
                f"{insight['title']}**"
            )

            st.write(
                insight["text"]
            )

    else:

        st.info(
            "Not enough completed race data is available "
            "to generate season intelligence."
        )


elif selected_section == "CIRCUIT":

    st.markdown(f"## CIRCUIT // {selected_season}")
    st.caption(
        "Grand Prix intelligence — race results, podium, "
        "position gains and constructor performance."
    )

    circuits = get_circuits(selected_season)

    if circuits:

        # -------------------------------------------------
        # GRAND PRIX SELECTION
        # -------------------------------------------------

        selected_circuit = st.selectbox(
            "SELECT GRAND PRIX",
             circuits,
    )

    # -------------------------------------------------
    # SELECTED CIRCUIT VISUAL
    # -------------------------------------------------

    circuit_filename = (
        selected_circuit
        .lower()
        .replace(" ", "_")
        .replace("/", "_")
    )

    circuit_image_path = os.path.join(
        "assets",
        f"{circuit_filename}.png",
    )

    circuit_visual, circuit_identity = st.columns(
        [0.75, 2.25]
    )

    with circuit_visual:

        if os.path.exists(circuit_image_path):

            st.image(
                circuit_image_path,
                use_container_width=True,
            )

            with circuit_identity:

                st.markdown(
                f"""
<div style="padding: 30px 10px;">
    <div style="
        color: #ff1010;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 3px;
        text-transform: uppercase;
        margin-bottom: 10px;
    ">SELECTED CIRCUIT</div>
    <div style="
        color: #ffffff;
        font-size: 32px;
        font-weight: 900;
        line-height: 1.1;
    ">{selected_circuit}</div>
    <div style="
        width: 55px;
        height: 4px;
        background: #ff1010;
        margin-top: 18px;
        transform: skewX(-25deg);
    "></div>
</div>
                """,
                unsafe_allow_html=True,
            )

    # Find the selected race in the season schedule
    selected_race = races[
        races["EventName"] == selected_circuit
    ]

    if not selected_race.empty:

            round_number = int(
                selected_race.iloc[0]["RoundNumber"]
            )

            with st.spinner(
                f"Building intelligence for "
                f"{selected_circuit}..."
            ):
                race_data = get_race_analytics(
                    selected_season,
                    round_number,
                )

            race_results = race_data["results"]
            podium = race_data["podium"]
            constructor_performance = race_data[
                "constructor_performance"
            ]

            # ---------------------------------------------
            # CHECK IF RACE DATA EXISTS
            # ---------------------------------------------

            if not race_results.empty:

                st.markdown("---")
                st.markdown(
                    f"### {selected_circuit.upper()} // RACE INTELLIGENCE"
                )

                # -----------------------------------------
                # PODIUM + RACE KPI CARDS
                # -----------------------------------------

                kpi1, kpi2, kpi3, kpi4 = st.columns(4)

                with kpi1:

                    if len(podium) >= 1:
                        winner = podium.iloc[0].get(
                            "FullName",
                            "N/A"
                        )
                        st.metric(
                            "RACE WINNER",
                            winner
                        )
                    else:
                        st.metric(
                            "RACE WINNER",
                            "N/A"
                        )

                with kpi2:

                    if len(podium) >= 2:
                        second = podium.iloc[1].get(
                            "FullName",
                            "N/A"
                        )
                        st.metric(
                            "P2",
                            second
                        )
                    else:
                        st.metric(
                            "P2",
                            "N/A"
                        )

                with kpi3:

                    if len(podium) >= 3:
                        third = podium.iloc[2].get(
                            "FullName",
                            "N/A"
                        )
                        st.metric(
                            "P3",
                            third
                        )
                    else:
                        st.metric(
                            "P3",
                            "N/A"
                        )

                with kpi4:

                    if "PositionChange" in race_results.columns:

                        valid_changes = race_results[
                            race_results["PositionChange"].notna()
                        ]

                        if not valid_changes.empty:

                            biggest_mover_row = (
                                valid_changes
                                .sort_values(
                                    "PositionChange",
                                    ascending=False
                                )
                                .iloc[0]
                            )

                            biggest_mover = (
                                biggest_mover_row.get(
                                    "Abbreviation",
                                    biggest_mover_row.get(
                                        "FullName",
                                        "N/A"
                                    )
                                )
                            )

                            positions_gained = int(
                                biggest_mover_row[
                                    "PositionChange"
                                ]
                            )

                            st.metric(
                                "BIGGEST MOVER",
                                biggest_mover,
                                f"+{positions_gained} positions"
                            )

                        else:
                            st.metric(
                                "BIGGEST MOVER",
                                "N/A"
                            )

                    else:
                        st.metric(
                            "BIGGEST MOVER",
                            "N/A"
                        )

                st.markdown("---")

                # -----------------------------------------
                # RACE RESULTS
                # -----------------------------------------

                st.markdown("### RACE RESULTS")

                result_columns = [
                    column
                    for column in [
                        "Position",
                        "FullName",
                        "TeamName",
                        "GridPosition",
                        "PositionChange",
                        "Points",
                        "Status",
                    ]
                    if column in race_results.columns
                ]

                race_table = race_results[
                    result_columns
                ].copy()

                race_table = race_table.rename(
                    columns={
                        "FullName": "Driver",
                        "TeamName": "Constructor",
                        "GridPosition": "Grid",
                        "PositionChange": "Positions Gained/Lost",
                    }
                )

                st.dataframe(
                    race_table,
                    use_container_width=True,
                    hide_index=True,
                )

                st.markdown("---")

                # -----------------------------------------
                # GRID VS FINISH
                # -----------------------------------------

                st.markdown(
                    "### GRID POSITION VS FINISHING POSITION"
                )

                if (
                    "GridPosition" in race_results.columns
                    and "Position" in race_results.columns
                    and "Abbreviation" in race_results.columns
                ):

                    grid_finish_data = (
                        race_results[
                            [
                                "Abbreviation",
                                "GridPosition",
                                "Position",
                            ]
                        ]
                        .dropna()
                        .copy()
                    )

                    if not grid_finish_data.empty:

                        grid_finish_chart = px.scatter(
                            grid_finish_data,
                            x="GridPosition",
                            y="Position",
                            text="Abbreviation",
                            title=(
                                f"{selected_circuit} — "
                                "Grid vs Finish"
                            ),
                            labels={
                                "GridPosition": "Starting Grid Position",
                                "Position": "Finishing Position",
                            },
                            color_discrete_sequence=[
                                "#FF1010"
                            ],
                        )

                        grid_finish_chart.update_traces(
                            marker=dict(
                                size=14
                            ),
                            textposition="top center",
                        )

                        grid_finish_chart.update_layout(
                            template="plotly_dark",
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            showlegend=False,
                            yaxis=dict(
                                autorange="reversed"
                            ),
                            xaxis=dict(
                                autorange="reversed"
                            ),
                        )

                        st.plotly_chart(
                            grid_finish_chart,
                            use_container_width=True,
                        )

                st.markdown("---")

                # -----------------------------------------
                # POSITION GAINS AND LOSSES
                # -----------------------------------------

                st.markdown(
                    "### POSITION GAINS & LOSSES"
                )

                if (
                    "PositionChange"
                    in race_results.columns
                    and "Abbreviation"
                    in race_results.columns
                ):

                    position_data = (
                        race_results[
                            [
                                "Abbreviation",
                                "PositionChange",
                            ]
                        ]
                        .dropna()
                        .sort_values(
                            "PositionChange",
                            ascending=True
                        )
                    )

                    if not position_data.empty:

                        position_chart = px.bar(
                            position_data,
                            x="PositionChange",
                            y="Abbreviation",
                            orientation="h",
                            title=(
                                f"{selected_circuit} — "
                                "Positions Gained / Lost"
                            ),
                            labels={
                                "PositionChange":
                                "Positions Gained / Lost",
                                "Abbreviation":
                                "Driver",
                            },
                            color_discrete_sequence=[
                                "#FF1010"
                            ],
                        )

                        position_chart.update_layout(
                            template="plotly_dark",
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            showlegend=False,
                        )

                        st.plotly_chart(
                            position_chart,
                            use_container_width=True,
                        )

                st.markdown("---")

                # -----------------------------------------
                # CONSTRUCTOR PERFORMANCE
                # -----------------------------------------

                st.markdown(
                    "### CONSTRUCTOR PERFORMANCE"
                )

                if not constructor_performance.empty:

                    st.dataframe(
                        constructor_performance,
                        use_container_width=True,
                        hide_index=True,
                    )

                    constructor_race_chart = px.bar(
                        constructor_performance,
                        x="TeamName",
                        y="Points",
                        color="TeamName",
                        title=(
                            f"{selected_circuit} — "
                            "Constructor Points"
                        ),
                        labels={
                            "TeamName": "Constructor",
                            "Points": "Race Points",
                        },
                        color_discrete_map={
                            "Ferrari": "#E80020",
                            "Mercedes": "#27F4D2",
                            "Red Bull Racing": "#3671C6",
                            "McLaren": "#FF8000",
                            "Aston Martin": "#229971",
                            "Alpine": "#FF87BC",
                            "Williams": "#64C4FF",
                            "Haas F1 Team": "#B6BABD",
                            "RB": "#6692FF",
                            "Racing Bulls": "#6692FF",
                            "Kick Sauber": "#52E252",
                            "Sauber": "#52E252",
                            "Audi": "#F50537",
                            "Cadillac": "#FFFFFF",
                        },
                    )

                    constructor_race_chart.update_layout(
                        template="plotly_dark",
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        xaxis_tickangle=-35,
                        showlegend=False,
                    )

                    st.plotly_chart(
                        constructor_race_chart,
                        use_container_width=True,
                    )
                    # -----------------------------------------
                # RACE IQ INSIGHTS
                # -----------------------------------------

                st.markdown("---")
                st.markdown("### 🧠 RACE IQ INSIGHTS")

                circuit_insights = get_race_iq_insights(
                    selected_season,
                    "CIRCUIT",
                    selected_entity=selected_circuit,
                    round_number=round_number,
                )

                if circuit_insights:

                    for insight in circuit_insights:

                        st.markdown(
                    f"""
<div style="
    background: linear-gradient(
        135deg,
        rgba(255, 255, 255, 0.045),
        rgba(255, 16, 16, 0.025)
    );
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-left: 4px solid #ff1010;
    border-radius: 8px;
    padding: 18px 20px;
    margin-bottom: 14px;
">
    <div style="
        color: #ff1010;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 6px;
    ">{insight['type']}</div>
    <div style="
        color: #ffffff;
        font-size: 18px;
        font-weight: 800;
        margin-bottom: 8px;
    ">{insight['title']}</div>
    <div style="
        color: rgba(255, 255, 255, 0.78);
        font-size: 14px;
        line-height: 1.6;
    ">{insight['text']}</div>
</div>
                    """,
                    unsafe_allow_html=True,
                )

                else:

                    st.info(
                        "Not enough race data is available "
                        "to generate circuit intelligence."
                    )
            else:

                st.info(
                    f"No completed race results are available "
                    f"for the {selected_circuit}. "
                    f"The race may not have taken place yet."
                )
    else:        

        st.warning(
            "No circuit data is available for this season."
        )

elif selected_section == "DRIVER":

    st.markdown(f"## DRIVER // {selected_season}")
    st.caption(
        "Individual driver intelligence — championship performance, "
        "race progression, consistency, recent form and head-to-head analysis."
    )

    # -----------------------------------------------------
    # LOAD DRIVER ANALYTICS
    # -----------------------------------------------------

    with st.spinner(
        f"Building {selected_season} driver intelligence..."
    ):
        driver_data = get_driver_analytics(
            selected_season
        )

    driver_summary = driver_data[
        "driver_summary"
    ]

    race_by_race = driver_data[
        "race_by_race"
    ]

    if (
        not driver_summary.empty
        and "FullName" in driver_summary.columns
    ):

        driver_names = (
            driver_summary["FullName"]
            .dropna()
            .tolist()
        )

        # -------------------------------------------------
        # DRIVER SELECTION
        # -------------------------------------------------

        selected_driver = st.selectbox(
            "SELECT DRIVER",
            driver_names,
        )

        selected_summary = driver_summary[
            driver_summary["FullName"]
            == selected_driver
        ]

        if not selected_summary.empty:

            selected_summary = (
                selected_summary.iloc[0]
            )

            abbreviation = selected_summary[
                "Abbreviation"
            ]

            team_name = selected_summary[
                "TeamName"
            ]

            driver_races = race_by_race[
                race_by_race["Abbreviation"]
                == abbreviation
            ].copy()

            driver_races = driver_races.sort_values(
                "RoundNumber"
            )

            # ---------------------------------------------
            # DRIVER IDENTITY
            # ---------------------------------------------

            st.markdown("---")

            st.markdown(
                f"### {selected_driver.upper()} // {team_name}"
            )

            # ---------------------------------------------
            # PRIMARY KPI CARDS
            # ---------------------------------------------

            kpi1, kpi2, kpi3, kpi4 = st.columns(4)

            with kpi1:
                st.metric(
                    "CHAMPIONSHIP POSITION",
                    f"P{int(selected_summary['ChampionshipPosition'])}"
                )

            with kpi2:
                st.metric(
                    "CHAMPIONSHIP POINTS",
                    f"{selected_summary['Points']:.0f}"
                )

            with kpi3:
                st.metric(
                    "WINS",
                    int(selected_summary["Wins"])
                )

            with kpi4:
                st.metric(
                    "PODIUMS",
                    int(selected_summary["Podiums"])
                )

            kpi5, kpi6, kpi7, kpi8 = st.columns(4)

            with kpi5:
                st.metric(
                    "DNFs / NON-FINISHES",
                    int(selected_summary["DNFs"])
                )

            with kpi6:

                average_grid = selected_summary[
                    "AverageGrid"
                ]

                st.metric(
                    "AVERAGE GRID",
                    (
                        f"P{average_grid:.0f}"
                        if average_grid == average_grid
                        else "N/A"
                    )
                )

            with kpi7:

                average_finish = selected_summary[
                    "AverageFinish"
                ]

                st.metric(
                    "AVERAGE FINISH",
                    (
                        f"P{average_finish:.0f}"
                        if average_finish == average_finish
                        else "N/A"
                    )
                )

            with kpi8:

                average_change = selected_summary[
                    "AveragePositionChange"
                ]

                if average_change == average_change:

                    change_display = (
                        f"+{average_change:.1f}"
                        if average_change > 0
                        else f"{average_change:.1f}"
                    )

                else:
                    change_display = "N/A"

                st.metric(
                    "AVG POSITIONS GAINED / LOST",
                    change_display
                )

            st.markdown("---")

            # ---------------------------------------------
            # POINTS PROGRESSION
            # ---------------------------------------------

            st.markdown(
                "### CHAMPIONSHIP POINTS PROGRESSION"
            )

            if (
                not driver_races.empty
                and "CumulativePoints"
                in driver_races.columns
            ):

                points_chart = px.line(
                    driver_races,
                    x="EventName",
                    y="CumulativePoints",
                    markers=True,
                    title=(
                        f"{selected_driver} — "
                        "Season Points Progression"
                    ),
                    labels={
                        "EventName": "Grand Prix",
                        "CumulativePoints":
                        "Cumulative Championship Points",
                    },
                    color_discrete_sequence=[
                        "#FF1010"
                    ],
                )

                points_chart.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    xaxis_tickangle=-45,
                    showlegend=False,
                )

                st.plotly_chart(
                    points_chart,
                    use_container_width=True,
                )

            st.markdown("---")

            # ---------------------------------------------
            # GRID VS FINISH PERFORMANCE
            # ---------------------------------------------

            st.markdown(
                "### QUALIFYING TO RACE CONVERSION"
            )

            if (
                "GridPosition" in driver_races.columns
                and "Position" in driver_races.columns
            ):

                performance_data = driver_races[
                    [
                        "EventName",
                        "GridPosition",
                        "Position",
                    ]
                ].dropna()

                if not performance_data.empty:

                    performance_chart = px.line(
                        performance_data,
                        x="EventName",
                        y=[
                            "GridPosition",
                            "Position"
                        ],
                        markers=True,
                        title=(
                            f"{selected_driver} — "
                            "Grid Position vs Finish"
                        ),
                        labels={
                            "EventName": "Grand Prix",
                            "value": "Position",
                            "variable": "Performance",
                        },
                    )

                    performance_chart.update_layout(
                        template="plotly_dark",
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        xaxis_tickangle=-45,
                        yaxis=dict(
                            autorange="reversed"
                        ),
                    )

                    st.plotly_chart(
                        performance_chart,
                        use_container_width=True,
                    )

            st.markdown("---")

            # ---------------------------------------------
            # RECENT FORM
            # ---------------------------------------------

            st.markdown("### RECENT FORM")

            recent_races = (
                driver_races
                .sort_values(
                    "RoundNumber"
                )
                .tail(5)
                .copy()
            )

            if not recent_races.empty:

                recent_columns = [
                    column
                    for column in [
                        "EventName",
                        "GridPosition",
                        "Position",
                        "PositionChange",
                        "Points",
                        "Status",
                    ]
                    if column in recent_races.columns
                ]

                recent_table = recent_races[
                    recent_columns
                ].copy()
                
        
                recent_table = recent_table.rename(
                    columns={
                        "EventName":
                        "Grand Prix",
                        "GridPosition":
                        "Grid",
                        "Position":
                        "Finish",
                        "PositionChange":
                        "Positions Gained/Lost",
                    }
                )

                st.dataframe(
                    recent_table,
                    use_container_width=True,
                    hide_index=True,
                )

            st.markdown("---")

            # ---------------------------------------------
            # RACE-BY-RACE PERFORMANCE
            # ---------------------------------------------

            st.markdown(
                "### RACE-BY-RACE PERFORMANCE"
            )

            race_columns = [
                column
                for column in [
                    "RoundNumber",
                    "EventName",
                    "GridPosition",
                    "Position",
                    "PositionChange",
                    "Points",
                    "CumulativePoints",
                    "Status",
                ]
                if column in driver_races.columns
            ]

            race_table = driver_races[
                race_columns
            ].copy()

            race_table = race_table.rename(
                columns={
                    "RoundNumber": "Round",
                    "EventName": "Grand Prix",
                    "GridPosition": "Grid",
                    "Position": "Finish",
                    "PositionChange":
                    "Positions Gained/Lost",
                    "CumulativePoints":
                    "Season Points",
                }
            )

            st.dataframe(
                race_table,
                use_container_width=True,
                hide_index=True,
            )

        # -------------------------------------------------
        # DRIVER HEAD-TO-HEAD
        # -------------------------------------------------

        st.markdown("---")
        st.markdown("## DRIVER A 🆚 DRIVER B")

        st.caption(
            "Compare two drivers across championship and "
            "race performance metrics."
        )

        compare1, compare2 = st.columns(2)

        with compare1:

            driver_a = st.selectbox(
                "DRIVER A",
                driver_names,
                index=0,
            )

        with compare2:

            default_b_index = (
                1
                if len(driver_names) > 1
                else 0
            )

            driver_b = st.selectbox(
                "DRIVER B",
                driver_names,
                index=default_b_index,
            )

        summary_a = driver_summary[
            driver_summary["FullName"]
            == driver_a
        ]

        summary_b = driver_summary[
            driver_summary["FullName"]
            == driver_b
        ]

        if (
            not summary_a.empty
            and not summary_b.empty
        ):

            summary_a = summary_a.iloc[0]
            summary_b = summary_b.iloc[0]

            st.markdown(
                f"### {driver_a.upper()} "
                f"🆚 {driver_b.upper()}"
            )

            comparison_data = {
                "Metric": [
                    "Championship Position",
                    "Points",
                    "Wins",
                    "Podiums",
                    "DNFs",
                    "Average Grid",
                    "Average Finish",
                    "Average Position Gain/Loss",
                ],
                driver_a: [
                    int(
                        summary_a[
                            "ChampionshipPosition"
                        ]
                    ),
                    round(
                        summary_a["Points"],
                        1
                    ),
                    int(summary_a["Wins"]),
                    int(summary_a["Podiums"]),
                    int(summary_a["DNFs"]),
                    round(
                        summary_a["AverageGrid"],
                        2
                    ),
                    round(
                        summary_a["AverageFinish"],
                        2
                    ),
                    round(
                        summary_a[
                            "AveragePositionChange"
                        ],
                        2
                    ),
                ],
                driver_b: [
                    int(
                        summary_b[
                            "ChampionshipPosition"
                        ]
                    ),
                    round(
                        summary_b["Points"],
                        1
                    ),
                    int(summary_b["Wins"]),
                    int(summary_b["Podiums"]),
                    int(summary_b["DNFs"]),
                    round(
                        summary_b["AverageGrid"],
                        2
                    ),
                    round(
                        summary_b["AverageFinish"],
                        2
                    ),
                    round(
                        summary_b[
                            "AveragePositionChange"
                        ],
                        2
                    ),
                ],
            }

            import pandas as pd

            comparison_table = pd.DataFrame(
                comparison_data
            )

            st.dataframe(
                comparison_table,
                use_container_width=True,
                hide_index=True,
            )

            # ---------------------------------------------
            # HEAD-TO-HEAD POINTS PROGRESSION
            # ---------------------------------------------

            abbreviations = [
                summary_a["Abbreviation"],
                summary_b["Abbreviation"],
            ]

            comparison_races = race_by_race[
                race_by_race[
                    "Abbreviation"
                ].isin(abbreviations)
            ].copy()

            if not comparison_races.empty:

                comparison_chart = px.line(
                    comparison_races,
                    x="EventName",
                    y="CumulativePoints",
                    color="FullName",
                    markers=True,
                    title=(
                        f"{driver_a} vs {driver_b} — "
                        "Championship Points Progression"
                    ),
                    labels={
                        "EventName": "Grand Prix",
                        "CumulativePoints":
                        "Championship Points",
                        "FullName": "Driver",
                    },
                )

                comparison_chart.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    xaxis_tickangle=-45,
                )

                st.plotly_chart(
                    comparison_chart,
                    use_container_width=True,
                )

    else:

        st.warning(
            "No completed driver race data is "
            "available for this season."
        )

elif selected_section == "CONSTRUCTOR":

    st.markdown(f"## CONSTRUCTOR // {selected_season}")
    st.caption(
        "Team command centre — championship performance, "
        "driver contribution, season progression and recent form."
    )

    # -----------------------------------------------------
    # LOAD CONSTRUCTOR ANALYTICS
    # -----------------------------------------------------

    with st.spinner(
        f"Building {selected_season} constructor intelligence..."
    ):
        constructor_data = get_constructor_analytics(
            selected_season
        )

    constructor_summary = constructor_data[
        "constructor_summary"
    ]

    driver_contributions = constructor_data[
        "driver_contributions"
    ]

    constructor_races = constructor_data[
        "race_by_race"
    ]

    if not constructor_summary.empty:

        constructor_names = (
            constructor_summary["Constructor"]
            .dropna()
            .tolist()
        )

        # -------------------------------------------------
        # CONSTRUCTOR SELECTION
        # -------------------------------------------------

        selected_constructor = st.selectbox(
            "SELECT CONSTRUCTOR",
            constructor_names,
        )

        selected_summary = constructor_summary[
            constructor_summary["Constructor"]
            == selected_constructor
        ]

        if not selected_summary.empty:

            selected_summary = selected_summary.iloc[0]

            team_drivers = driver_contributions[
                driver_contributions["TeamName"]
                == selected_constructor
            ].copy()

            team_races = constructor_races[
                constructor_races["TeamName"]
                == selected_constructor
            ].copy()

            team_races = team_races.sort_values(
                "RoundNumber"
            )

            # ---------------------------------------------
            # TEAM COLOUR
            # ---------------------------------------------

            team_colours = {
                "Ferrari": "#E80020",
                "Mercedes": "#27F4D2",
                "Red Bull Racing": "#3671C6",
                "McLaren": "#FF8000",
                "Aston Martin": "#229971",
                "Alpine": "#FF87BC",
                "Williams": "#64C4FF",
                "Haas F1 Team": "#B6BABD",
                "RB": "#6692FF",
                "Racing Bulls": "#6692FF",
                "Kick Sauber": "#52E252",
                "Sauber": "#52E252",
                "Audi": "#F50537",
                "Cadillac": "#FFFFFF",
            }

            team_colour = team_colours.get(
                selected_constructor,
                "#FF1010"
            )

            # ---------------------------------------------
            # CONSTRUCTOR IDENTITY
            # ---------------------------------------------

            st.markdown("---")

            st.markdown(
                f"### {selected_constructor.upper()} // TEAM COMMAND CENTRE"
            )

            # ---------------------------------------------
            # PRIMARY KPI CARDS
            # ---------------------------------------------

            kpi1, kpi2, kpi3, kpi4 = st.columns(4)

            with kpi1:

                st.metric(
                    "CHAMPIONSHIP POSITION",
                    f"P{int(selected_summary['ChampionshipPosition'])}"
                )

            with kpi2:

                st.metric(
                    "CHAMPIONSHIP POINTS",
                    f"{selected_summary['Points']:.0f}"
                )

            with kpi3:

                st.metric(
                    "WINS",
                    int(selected_summary["Wins"])
                )

            with kpi4:

                st.metric(
                    "PODIUMS",
                    int(selected_summary["Podiums"])
                )

            # ---------------------------------------------
            # SECONDARY KPI CARDS
            # ---------------------------------------------

            kpi5, kpi6, kpi7 = st.columns(3)

            with kpi5:

                average_grid = selected_summary[
                    "AverageGrid"
                ]

                st.metric(
                    "AVERAGE GRID",
                    (
                        f"P{average_grid:.0f}"
                        if average_grid == average_grid
                        else "N/A"
                    )
                )

            with kpi6:

                average_finish = selected_summary[
                    "AverageFinish"
                ]

                st.metric(
                    "AVERAGE FINISH",
                    (
                        f"P{average_finish:.0f}"
                        if average_finish == average_finish
                        else "N/A"
                    )
                )

            with kpi7:

                if not team_drivers.empty:

                    best_driver = (
                        team_drivers
                        .sort_values(
                            "Points",
                            ascending=False
                        )
                        .iloc[0]["FullName"]
                    )

                    st.metric(
                        "TOP POINTS CONTRIBUTOR",
                        best_driver
                    )

                else:

                    st.metric(
                        "TOP POINTS CONTRIBUTOR",
                        "N/A"
                    )

            st.markdown("---")

            # ---------------------------------------------
            # DRIVER LINE-UP & CONTRIBUTION
            # ---------------------------------------------

            st.markdown(
                "### DRIVER LINE-UP & POINTS CONTRIBUTION"
            )

            if not team_drivers.empty:

                driver_table = team_drivers[
                    [
                        "FullName",
                        "Abbreviation",
                        "Points",
                        "ContributionPercent",
                    ]
                ].copy()

                driver_table[
                    "ContributionPercent"
                ] = (
                    driver_table[
                        "ContributionPercent"
                    ]
                    .round(1)
                )

                driver_table = driver_table.rename(
                    columns={
                        "FullName": "Driver",
                        "Abbreviation": "Code",
                        "ContributionPercent":
                        "Team Points Contribution %",
                    }
                )

                st.dataframe(
                    driver_table,
                    use_container_width=True,
                    hide_index=True,
                )

                contribution_chart = px.pie(
                    team_drivers,
                    names="FullName",
                    values="Points",
                    title=(
                        f"{selected_constructor} — "
                        "Driver Points Split"
                    ),
                    hole=0.55,
                )

                contribution_chart.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                )

                st.plotly_chart(
                    contribution_chart,
                    use_container_width=True,
                )

            st.markdown("---")

            # ---------------------------------------------
            # CONSTRUCTOR POINTS PROGRESSION
            # ---------------------------------------------

            st.markdown(
                "### CONSTRUCTOR POINTS PROGRESSION"
            )

            if (
                not team_races.empty
                and "CumulativePoints"
                in team_races.columns
            ):

                points_chart = px.line(
                    team_races,
                    x="EventName",
                    y="CumulativePoints",
                    markers=True,
                    title=(
                        f"{selected_constructor} — "
                        "Season Points Progression"
                    ),
                    labels={
                        "EventName": "Grand Prix",
                        "CumulativePoints":
                        "Cumulative Championship Points",
                    },
                    color_discrete_sequence=[
                        team_colour
                    ],
                )

                points_chart.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    xaxis_tickangle=-45,
                    showlegend=False,
                )

                st.plotly_chart(
                    points_chart,
                    use_container_width=True,
                )

            st.markdown("---")

            # ---------------------------------------------
            # QUALIFYING TO RACE CONVERSION
            # ---------------------------------------------

            st.markdown(
                "### QUALIFYING TO RACE CONVERSION"
            )

            if (
                not team_races.empty
                and "AverageGrid" in team_races.columns
                and "AverageFinish" in team_races.columns
            ):

                conversion_data = team_races[
                    [
                        "EventName",
                        "AverageGrid",
                        "AverageFinish",
                    ]
                ].dropna()

                if not conversion_data.empty:

                    conversion_chart = px.line(
                        conversion_data,
                        x="EventName",
                        y=[
                            "AverageGrid",
                            "AverageFinish",
                        ],
                        markers=True,
                        title=(
                            f"{selected_constructor} — "
                            "Average Grid vs Average Finish"
                        ),
                        labels={
                            "EventName": "Grand Prix",
                            "value": "Average Position",
                            "variable": "Performance",
                        },
                    )

                    conversion_chart.update_layout(
                        template="plotly_dark",
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        xaxis_tickangle=-45,
                        yaxis=dict(
                            autorange="reversed"
                        ),
                    )

                    st.plotly_chart(
                        conversion_chart,
                        use_container_width=True,
                    )

            st.markdown("---")

            # ---------------------------------------------
            # RECENT TEAM FORM
            # ---------------------------------------------

            st.markdown(
                "### RECENT TEAM FORM"
            )

            recent_races = (
                team_races
                .sort_values(
                    "RoundNumber"
                )
                .tail(5)
                .copy()
            )

            if not recent_races.empty:

                recent_columns = [
                    column
                    for column in [
                        "EventName",
                        "Points",
                        "AverageGrid",
                        "AverageFinish",
                    ]
                    if column in recent_races.columns
                ]

                recent_table = recent_races[
                    recent_columns
                ].copy()
                if "AverageGrid" in recent_table.columns:
                    recent_table["AverageGrid"] = (
                        recent_table["AverageGrid"]
                        .round()
                        .astype("Int64")
                    )

                if "AverageFinish" in recent_table.columns:
                    recent_table["AverageFinish"] = (
                        recent_table["AverageFinish"]
                        .round()
                        .astype("Int64")
                    )

                recent_table = recent_table.rename(
                    columns={
                        "EventName": "Grand Prix",
                        "AverageGrid":
                        "Average Grid",
                        "AverageFinish":
                        "Average Finish",
                    }
                )

                st.dataframe(
                    recent_table,
                    use_container_width=True,
                    hide_index=True,
                )

            st.markdown("---")

            # ---------------------------------------------
            # RACE-BY-RACE PERFORMANCE
            # ---------------------------------------------

            st.markdown(
                "### RACE-BY-RACE TEAM PERFORMANCE"
            )

            race_columns = [
                column
                for column in [
                    "RoundNumber",
                    "EventName",
                    "Points",
                    "CumulativePoints",
                    "AverageGrid",
                    "AverageFinish",
                ]
                if column in team_races.columns
            ]
            race_table = team_races[
                race_columns
            ].copy()

            if "AverageGrid" in race_table.columns:
                race_table["AverageGrid"] = (
                    race_table["AverageGrid"]
                    .round()
                    .astype("Int64")
                )

            if "AverageFinish" in race_table.columns:
                race_table["AverageFinish"] = (
                    race_table["AverageFinish"]
                    .round()
                    .astype("Int64")
                )

            race_table = race_table.rename(
                columns={
                    "RoundNumber": "Round",
                    "EventName": "Grand Prix",
                    "CumulativePoints":
                    "Season Points",
                    "AverageGrid":
                    "Average Grid",
                    "AverageFinish":
                    "Average Finish",
                }
            )

            st.dataframe(
                race_table,
                use_container_width=True,
                hide_index=True,
            )

    else:

        st.warning(
            "No completed constructor race data is "
            "available for this season."
        )