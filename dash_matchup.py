"""
BracketIQ — March Madness Matchup Simulator (Dash App).
Run: python dash_matchup.py  →  http://127.0.0.1:8050
"""
from __future__ import annotations

import dash
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from dash import Input, Output, dcc, html

from matchup_model import (
    get_team_stats,
    predict_neutral,
    validate_teams,
)
from team_config import TOURNAMENT_TEAMS, get_team_color

# ---------------------------------------------------------------------------
# Startup validation
# ---------------------------------------------------------------------------
print("Loading ratings and validating tournament teams...")
_resolved = validate_teams()
_available = sorted([d for d, r in _resolved.items() if r is not None])
if not _available:
    raise RuntimeError("No tournament teams could be resolved against the ratings table.")
print(f"{len(_available)} / {len(TOURNAMENT_TEAMS)} teams resolved OK.")

# Pick sensible defaults (first two 1-seeds that resolved)
_DEFAULTS = [_available[0], _available[1]] if len(_available) >= 2 else _available[:2]

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.DARKLY],
    title="BracketIQ Matchup Simulator",
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
)
server = app.server  # exposed for gunicorn / production WSGI

CARD_STYLE = {"borderRadius": "12px", "border": "1px solid #444"}
SLIDER_LABEL = {"fontSize": "0.85rem", "color": "#ccc"}


def _make_slider(id_: str, label: str, min_val, max_val, default, step) -> html.Div:
    return html.Div([
        html.Label(f"{label}: ", id=f"{id_}-label", style=SLIDER_LABEL),
        html.Span(str(default), id=f"{id_}-value", style={**SLIDER_LABEL, "fontWeight": "bold"}),
        dcc.Slider(
            id=id_,
            min=min_val, max=max_val, step=step, value=default,
            marks=None,
            tooltip={"placement": "bottom", "always_visible": False},
        ),
    ])


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------
app.layout = dbc.Container(
    fluid=True,
    className="py-4",
    children=[
        # Header
        dbc.Row(
            dbc.Col(
                html.H2(
                    [html.Span("\U0001F3C0  ", style={"fontSize": "1.6rem"}), "BracketIQ — March Madness Matchup Simulator"],
                    className="text-center mb-4",
                    style={"fontWeight": "700", "letterSpacing": "0.5px"},
                ),
                width=12,
            )
        ),

        # Team selectors + headline
        dbc.Row(
            [
                dbc.Col(
                    dbc.Card(
                        dbc.CardBody([
                            html.Label("TEAM A", className="text-muted small fw-bold"),
                            dcc.Dropdown(
                                id="team-a-dropdown",
                                options=[{"label": t, "value": t} for t in _available],
                                value=_DEFAULTS[0],
                                clearable=False,
                                style={"color": "#000"},
                            ),
                            html.Div(id="team-a-headline", className="mt-3 text-center"),
                        ]),
                        style=CARD_STYLE,
                        className="bg-dark",
                    ),
                    md=4,
                ),
                dbc.Col(
                    dbc.Card(
                        dbc.CardBody(html.Div(id="vs-headline", className="text-center")),
                        style={**CARD_STYLE, "minHeight": "180px"},
                        className="bg-dark d-flex align-items-center justify-content-center",
                    ),
                    md=4,
                ),
                dbc.Col(
                    dbc.Card(
                        dbc.CardBody([
                            html.Label("TEAM B", className="text-muted small fw-bold"),
                            dcc.Dropdown(
                                id="team-b-dropdown",
                                options=[{"label": t, "value": t} for t in _available],
                                value=_DEFAULTS[1] if len(_DEFAULTS) > 1 else _DEFAULTS[0],
                                clearable=False,
                                style={"color": "#000"},
                            ),
                            html.Div(id="team-b-headline", className="mt-3 text-center"),
                        ]),
                        style=CARD_STYLE,
                        className="bg-dark",
                    ),
                    md=4,
                ),
            ],
            className="mb-4",
        ),

        # Charts row
        dbc.Row(
            [
                dbc.Col(
                    dbc.Card(
                        dbc.CardBody(dcc.Graph(id="bar-chart", config={"displayModeBar": False})),
                        style=CARD_STYLE,
                        className="bg-dark",
                    ),
                    lg=4,
                ),
                dbc.Col(
                    dbc.Card(
                        dbc.CardBody(dcc.Graph(id="win-prob-chart", config={"displayModeBar": False})),
                        style=CARD_STYLE,
                        className="bg-dark",
                    ),
                    lg=4,
                ),
                dbc.Col(
                    dbc.Card(
                        dbc.CardBody(dcc.Graph(id="radar-chart", config={"displayModeBar": False})),
                        style=CARD_STYLE,
                        className="bg-dark",
                    ),
                    lg=4,
                ),
            ],
            className="mb-4",
        ),

        # Breakdown table
        dbc.Row(
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        html.H5("Stat Breakdown", className="mb-3"),
                        html.Div(id="breakdown-table"),
                    ]),
                    style=CARD_STYLE,
                    className="bg-dark",
                ),
                width=12,
            ),
            className="mb-4",
        ),

        # Sliders
        dbc.Row(
            dbc.Col(
                dbc.Card(
                    dbc.CardBody([
                        html.H5("User Preference Sliders", className="mb-3"),
                        dbc.Row([
                            dbc.Col(_make_slider("off-weight-slider", "Offensive Weight", 0.5, 1.5, 1.0, 0.05), md=4),
                            dbc.Col(_make_slider("def-weight-slider", "Defensive Weight", 0.5, 1.5, 1.0, 0.05), md=4),
                            dbc.Col(_make_slider("tempo-slider", "Tempo Preference", -5, 5, 0, 0.5), md=4),
                        ], className="mb-2"),
                        dbc.Row([
                            dbc.Col(_make_slider("sos-slider", "SOS Adjustment", -3, 3, 0, 0.25), md=4),
                            dbc.Col(_make_slider("chaos-slider", "Chaos Factor", 0, 5, 0, 0.25), md=4),
                            dbc.Col(_make_slider("nudge-slider", "Manual Margin Nudge (pts)", -5, 5, 0, 0.5), md=4),
                        ], className="mb-3"),
                        dbc.Row(
                            dbc.Col(
                                dbc.Button("Reset Sliders", id="reset-button", color="secondary", outline=True, size="sm"),
                                width="auto",
                            ),
                            justify="center",
                        ),
                    ]),
                    style=CARD_STYLE,
                    className="bg-dark",
                ),
                width=12,
            ),
        ),
    ],
)


# ---------------------------------------------------------------------------
# Callbacks
# ---------------------------------------------------------------------------
# Live slider value display
for _sid in ["off-weight-slider", "def-weight-slider", "tempo-slider", "sos-slider", "chaos-slider", "nudge-slider"]:
    @app.callback(Output(f"{_sid}-value", "children"), Input(_sid, "value"))
    def _update_val(v):
        return str(v)


@app.callback(
    [
        Output("team-a-headline", "children"),
        Output("team-b-headline", "children"),
        Output("vs-headline", "children"),
        Output("bar-chart", "figure"),
        Output("win-prob-chart", "figure"),
        Output("radar-chart", "figure"),
        Output("breakdown-table", "children"),
    ],
    [
        Input("team-a-dropdown", "value"),
        Input("team-b-dropdown", "value"),
        Input("off-weight-slider", "value"),
        Input("def-weight-slider", "value"),
        Input("tempo-slider", "value"),
        Input("sos-slider", "value"),
        Input("chaos-slider", "value"),
        Input("nudge-slider", "value"),
    ],
)
def update_prediction(team_a_disp, team_b_disp, off_w, def_w, tempo_pref, sos_adj, chaos, nudge):
    empty_fig = go.Figure().update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")

    # Same team guard
    if team_a_disp == team_b_disp:
        msg = html.P("Please select two different teams.", className="text-warning mt-3")
        return msg, msg, msg, empty_fig, empty_fig, empty_fig, msg

    kp_a = TOURNAMENT_TEAMS.get(team_a_disp)
    kp_b = TOURNAMENT_TEAMS.get(team_b_disp)
    stats_a = get_team_stats(kp_a) if kp_a else None
    stats_b = get_team_stats(kp_b) if kp_b else None

    if stats_a is None:
        warn = html.P(f"Ratings not available for {team_a_disp}", className="text-danger")
        return warn, html.Div(), html.Div(), empty_fig, empty_fig, empty_fig, html.Div()
    if stats_b is None:
        warn = html.P(f"Ratings not available for {team_b_disp}", className="text-danger")
        return html.Div(), warn, html.Div(), empty_fig, empty_fig, empty_fig, html.Div()

    weights = {
        "off_weight": off_w,
        "def_weight": def_w,
        "tempo_pref": tempo_pref,
        "sos_adj": sos_adj,
        "chaos": chaos,
        "nudge": nudge,
    }
    pred = predict_neutral(stats_a, stats_b, weights)

    color_a = get_team_color(stats_a["Team"], "a")
    color_b = get_team_color(stats_b["Team"], "b")
    name_a = stats_a["Team"]
    name_b = stats_b["Team"]

    # Headlines
    ha = html.Div([
        html.H3(f"{pred['win_prob_a']*100:.1f}%", style={"color": color_a, "fontWeight": "800", "marginBottom": "2px"}),
        html.P(f"Score: {pred['predicted_score_a']}", className="mb-0 text-muted"),
    ])
    hb = html.Div([
        html.H3(f"{pred['win_prob_b']*100:.1f}%", style={"color": color_b, "fontWeight": "800", "marginBottom": "2px"}),
        html.P(f"Score: {pred['predicted_score_b']}", className="mb-0 text-muted"),
    ])

    margin = pred["predicted_margin"]
    spread_str = f"{name_a} {margin:+.1f}" if margin >= 0 else f"{name_b} {abs(margin):+.1f}"
    winner = name_a if margin >= 0 else name_b
    winner_color = color_a if margin >= 0 else color_b

    vs_block = html.Div([
        html.Div("\U0001F3C0", style={"fontSize": "2.2rem"}),
        html.H4(f"{winner} wins", style={"color": winner_color, "fontWeight": "800", "marginTop": "4px", "marginBottom": "2px"}),
        html.P(f"Spread: {spread_str}", className="mb-1 text-muted"),
        html.P(f"Total: {pred['predicted_total']}", className="mb-0 text-muted"),
    ])

    # --- Bar chart (side-by-side AdjO / AdjD / AdjT / AdjEM) ---
    metrics = ["AdjO", "AdjD", "AdjT", "AdjEM"]
    vals_a = [stats_a[m] for m in metrics]
    vals_b = [stats_b[m] for m in metrics]

    bar_fig = go.Figure()
    bar_fig.add_trace(go.Bar(
        y=metrics, x=[-v for v in vals_a], orientation="h",
        name=name_a, marker_color=color_a, text=[f"{v:.1f}" for v in vals_a],
        textposition="inside", textfont=dict(color="white"),
    ))
    bar_fig.add_trace(go.Bar(
        y=metrics, x=vals_b, orientation="h",
        name=name_b, marker_color=color_b, text=[f"{v:.1f}" for v in vals_b],
        textposition="inside", textfont=dict(color="white"),
    ))
    bar_fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        barmode="overlay", bargap=0.35,
        xaxis=dict(showticklabels=False, zeroline=True, zerolinecolor="#555"),
        yaxis=dict(autorange="reversed"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        margin=dict(l=60, r=20, t=40, b=20), height=280,
        title=dict(text="Stat Comparison", font=dict(size=14)),
    )

    # --- Win probability donut ---
    wp_fig = go.Figure(go.Pie(
        values=[pred["win_prob_a"], pred["win_prob_b"]],
        labels=[name_a, name_b],
        hole=0.55,
        marker=dict(colors=[color_a, color_b]),
        textinfo="label+percent",
        textfont=dict(size=13),
        hoverinfo="label+percent",
        sort=False,
    ))
    wp_fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False, margin=dict(l=10, r=10, t=40, b=10), height=280,
        title=dict(text="Win Probability", font=dict(size=14)),
        annotations=[dict(text=f"{max(pred['win_prob_a'], pred['win_prob_b'])*100:.0f}%",
                          x=0.5, y=0.5, font_size=22, font_color="white", showarrow=False)],
    )

    # --- Radar chart ---
    cats = ["Offense", "Defense", "Tempo", "Luck", "SOS"]
    # Normalize: offense raw, defense inverted (lower=better → flip), tempo raw, luck raw, SOS raw
    def _norm_radar(stats):
        return [
            stats["AdjO"],
            140 - stats["AdjD"],  # invert so higher = better defense
            stats["AdjT"],
            stats["Luck"] * 100 + 50,  # scale luck to be visible
            stats["SOS_AdjEM"] * 3 + 50,  # scale SOS
        ]
    r_a = _norm_radar(stats_a)
    r_b = _norm_radar(stats_b)
    radar_fig = go.Figure()
    radar_fig.add_trace(go.Scatterpolar(r=r_a + [r_a[0]], theta=cats + [cats[0]],
                                        fill="toself", name=name_a, line_color=color_a, opacity=0.7))
    radar_fig.add_trace(go.Scatterpolar(r=r_b + [r_b[0]], theta=cats + [cats[0]],
                                        fill="toself", name=name_b, line_color=color_b, opacity=0.7))
    radar_fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[30, 130], showticklabels=False, gridcolor="#444"),
            angularaxis=dict(gridcolor="#444"),
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.05, xanchor="center", x=0.5),
        margin=dict(l=40, r=40, t=50, b=20), height=280,
        title=dict(text="Team Radar", font=dict(size=14)),
    )

    # --- Breakdown table ---
    rows = [
        ("Adj. Offensive Eff.", f"{stats_a['AdjO']:.1f}", f"{stats_b['AdjO']:.1f}"),
        ("Adj. Defensive Eff.", f"{stats_a['AdjD']:.1f}", f"{stats_b['AdjD']:.1f}"),
        ("Adj. Tempo", f"{stats_a['AdjT']:.1f}", f"{stats_b['AdjT']:.1f}"),
        ("Adj. Efficiency Margin", f"{stats_a['AdjEM']:+.1f}", f"{stats_b['AdjEM']:+.1f}"),
        ("Strength of Schedule (est.)", f"{stats_a['SOS_AdjEM']:+.1f}", f"{stats_b['SOS_AdjEM']:+.1f}"),
        ("Conference", stats_a["Conf"], stats_b["Conf"]),
        ("KenPom Rank", str(stats_a["Rk"]), str(stats_b["Rk"])),
    ]
    table = dbc.Table(
        [html.Thead(html.Tr([html.Th("Metric"), html.Th(name_a, style={"color": color_a}), html.Th(name_b, style={"color": color_b})]))] +
        [html.Tbody([html.Tr([html.Td(r[0]), html.Td(r[1]), html.Td(r[2])]) for r in rows])],
        bordered=True, hover=True, striped=True, size="sm", color="dark",
    )

    return ha, hb, vs_block, bar_fig, wp_fig, radar_fig, table


# Reset sliders
@app.callback(
    [
        Output("off-weight-slider", "value"),
        Output("def-weight-slider", "value"),
        Output("tempo-slider", "value"),
        Output("sos-slider", "value"),
        Output("chaos-slider", "value"),
        Output("nudge-slider", "value"),
    ],
    Input("reset-button", "n_clicks"),
    prevent_initial_call=True,
)
def reset_sliders(_):
    return 1.0, 1.0, 0, 0, 0, 0


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8050)
