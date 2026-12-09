"""Interactive IPL Cricket Stats Dashboard built with Streamlit."""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

st.set_page_config(
    page_title="IPL Cricket Stats Dashboard",
    page_icon="🏏",
    layout="wide",
)

sns.set_theme(style="whitegrid")
DATA_PATH = Path(__file__).parent / "data.csv"


@st.cache_data(ttl=2)
def load_default_data() -> pd.DataFrame:
    """Load the bundled IPL player dataset."""
    return pd.read_csv(DATA_PATH)


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Convert numeric columns safely and drop rows missing core fields."""
    cleaned = df.copy()
    for col in ("matches", "runs", "wickets", "strike_rate"):
        if col in cleaned.columns:
            cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")
    return cleaned.dropna(subset=["player", "team", "role", "matches", "runs", "wickets"])


def plot_top_scorers(df: pd.DataFrame):
    """Plot top 10 run scorers horizontally."""
    top = df.sort_values("runs", ascending=False).head(10).sort_values("runs", ascending=True)
    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    bars = ax.barh(top["player"], top["runs"], color="#1d3557")
    for bar in bars:
        ax.text(
            bar.get_width() + 8,
            bar.get_y() + bar.get_height() / 2,
            f"{int(bar.get_width())}",
            va="center",
            fontsize=9,
        )
    ax.set_xlabel("Runs")
    ax.set_title("Top Run Scorers (Orange Cap Race)", fontweight="bold")
    ax.set_xlim(0, max(top["runs"].max() * 1.15, 10))
    fig.tight_layout()
    return fig


def plot_top_wickets(df: pd.DataFrame):
    """Plot top wicket takers horizontally."""
    bowlers = df[df["wickets"] > 0].sort_values("wickets", ascending=False).head(10)
    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    if bowlers.empty:
        ax.text(0.5, 0.5, "No wicket data in selection", ha="center", va="center")
        ax.axis("off")
    else:
        bowlers = bowlers.sort_values("wickets", ascending=True)
        bars = ax.barh(bowlers["player"], bowlers["wickets"], color="#6a0dad")
        for bar in bars:
            ax.text(
                bar.get_width() + 0.3,
                bar.get_y() + bar.get_height() / 2,
                f"{int(bar.get_width())}",
                va="center",
                fontsize=9,
            )
        ax.set_xlabel("Wickets")
        ax.set_title("Top Wicket Takers (Purple Cap Race)", fontweight="bold")
        ax.set_xlim(0, max(bowlers["wickets"].max() * 1.18, 5))
    fig.tight_layout()
    return fig


def plot_runs_vs_strike_rate(df: pd.DataFrame):
    """Plot runs against strike rate grouped by player role."""
    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    plot_df = df[df["runs"] > 0]
    if plot_df.empty:
        ax.text(0.5, 0.5, "No batting stats in selection", ha="center", va="center")
        ax.axis("off")
    else:
        sns.scatterplot(
            data=plot_df,
            x="strike_rate",
            y="runs",
            hue="role",
            size="matches",
            sizes=(60, 240),
            alpha=0.85,
            ax=ax,
        )
        ax.set_xlabel("Strike Rate")
        ax.set_ylabel("Runs")
        ax.set_title("Runs vs. Strike Rate by Role", fontweight="bold")
        ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    return fig


def plot_team_runs(df: pd.DataFrame):
    """Plot total runs aggregated by team."""
    team_totals = (
        df.groupby("team", as_index=False)["runs"]
        .sum()
        .sort_values("runs", ascending=True)
    )
    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    ax.barh(team_totals["team"], team_totals["runs"], color="#e76f51")
    ax.set_xlabel("Total Runs (Selected Players)")
    ax.set_title("Runs Breakdown by Team", fontweight="bold")
    fig.tight_layout()
    return fig


def main():
    st.title("🏏 IPL Cricket Stats Dashboard")
    st.caption("Built with Python, Pandas, Matplotlib, Seaborn & Streamlit")

    with st.sidebar:
        st.header("Filters")
        uploaded = st.file_uploader("Optional: Upload your own IPL CSV", type=["csv"])
        raw_df = pd.read_csv(uploaded) if uploaded else load_default_data()
        df = clean_dataframe(raw_df)

        search = st.text_input("Search player", placeholder="e.g. Kohli, Bumrah")

        teams = sorted(df["team"].dropna().unique())
        selected_teams = st.multiselect("Team", teams, default=teams)

        roles = sorted(df["role"].dropna().unique())
        selected_roles = st.multiselect("Role", roles, default=roles)

        min_matches = st.slider(
            "Minimum Matches",
            int(df["matches"].min()),
            int(df["matches"].max()),
            int(df["matches"].min()),
        )

    filtered = df[
        df["team"].isin(selected_teams)
        & df["role"].isin(selected_roles)
        & (df["matches"] >= min_matches)
    ]
    if search.strip():
        filtered = filtered[
            filtered["player"].str.contains(search.strip(), case=False, na=False)
        ]

    if filtered.empty:
        st.warning("No players match your filters. Try expanding your sidebar selection.")
        return

    orange = filtered.sort_values("runs", ascending=False).iloc[0]
    purple = filtered.sort_values("wickets", ascending=False).iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Players", len(filtered))
    c2.metric("Total Runs", f"{int(filtered['runs'].sum()):,}")
    c3.metric("Orange Cap Leader", orange["player"], f"{int(orange['runs'])} runs")
    c4.metric("Purple Cap Leader", purple["player"], f"{int(purple['wickets'])} wkts")

    if st.button("🎲 Random Player Spotlight"):
        pick = filtered.sample(1).iloc[0]
        st.info(
            f"**{pick['player']}** ({pick['team']} • {pick['role']}) — "
            f"{int(pick['matches'])} matches, {int(pick['runs'])} runs, "
            f"{int(pick['wickets'])} wickets, SR {pick['strike_rate']:.1f}"
        )

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        st.pyplot(plot_top_scorers(filtered))
    with col2:
        st.pyplot(plot_top_wickets(filtered))

    col3, col4 = st.columns(2)
    with col3:
        st.pyplot(plot_runs_vs_strike_rate(filtered))
    with col4:
        st.pyplot(plot_team_runs(filtered))

    st.subheader("Player Stats Table")
    st.dataframe(
        filtered.sort_values("runs", ascending=False).reset_index(drop=True),
        width="stretch",
    )


if __name__ == "__main__":
    main()
