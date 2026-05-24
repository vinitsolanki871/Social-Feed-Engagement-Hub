import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from database import init_db
from queries import (
    get_kpis, get_feed, get_top_liked_posts, get_most_active_users,
    get_trending_hashtags, get_engagement_by_category,
    get_engagement_over_time, get_post_heatmap, get_top_users_by_engagement,
    get_usernames, get_hashtag_list, get_categories,
)
from ml_model import predict_engagement, get_feature_importance, train_model, MODEL_PATH
from pathlib import Path
import os

st.set_page_config(
    page_title="SocialVerse",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

css_path = Path(__file__).parent / "style.css"
if css_path.exists():
    css = css_path.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

# Chart theme — all colors valid 6-digit hex or rgba()
CHART_THEME = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#b8ffb4",
    font=dict(family="Share Tech Mono, monospace"),
    colorway=["#00ff41", "#00cc33", "#39ff14", "#7fff00", "#00ff88", "#33ff66"],
    legend=dict(
        font=dict(color="#00cc33"),
        bgcolor="rgba(2,12,3,0.7)",
        bordercolor="rgba(0,255,65,0.15)",
        borderwidth=1,
    ),
)

def apply_theme(fig, **extra):
    fig.update_layout(**CHART_THEME, margin=dict(l=20, r=20, t=46, b=20), **extra)
    fig.update_xaxes(
        gridcolor="rgba(0,255,65,0.05)",
        zerolinecolor="rgba(0,255,65,0.1)",
        linecolor="rgba(0,255,65,0.12)",
        tickfont=dict(color="#00cc33"),
    )
    fig.update_yaxes(
        gridcolor="rgba(0,255,65,0.05)",
        zerolinecolor="rgba(0,255,65,0.1)",
        linecolor="rgba(0,255,65,0.12)",
        tickfont=dict(color="#00cc33"),
    )
    return fig

# Init
init_db()

# Sidebar
with st.sidebar:
    st.image("socialverse_logo.png", width=96)
    st.markdown(
        """
        <div style='margin: 0 0 1rem 0;'>
            <h2 style='margin:0;font-size:1.8rem;color:#00ff41;'>SocialVerse</h2>
            <p style='margin:0;font-size:0.95rem;color:#b8ffb4;line-height:1.4;'>Social feed engagement analytics</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<p class="sidebar-label">🧭 Feed Filters</p>', unsafe_allow_html=True)

    users_list      = get_usernames()
    hashtags_list   = get_hashtag_list()
    categories_list = get_categories()

    sel_user     = st.selectbox("👤 User", users_list)
    sel_hashtag  = st.selectbox("🏷 Hashtag", hashtags_list)
    sel_category = st.selectbox("📂 Category", categories_list)

    st.markdown('<p class="sidebar-label" style="margin-top:1.4rem;">📅 Date Range</p>', unsafe_allow_html=True)
    date_from = st.date_input("From", value=pd.Timestamp("2024-01-01"))
    date_to   = st.date_input("To", value=pd.Timestamp.today())

    st.markdown("---")
    st.caption("🐍 Python · 🌐 Streamlit · 🗄️ SQLite · 🤖 Scikit-learn")

# Header
st.markdown("""
<div style="margin-top: 1rem; margin-bottom: 2rem;">
    <h1 style="font-size: 2.5rem; font-weight: 800; background: linear-gradient(135deg, #00ff41 20%, #008f11 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem;">
        Social Feed Engagement Hub
    </h1>
    <p style="font-size: 1.1rem; color: #00cc33; margin: 0; line-height: 1.5;">
        Monitor engagement performance, analyze social feed trends, and run predictive machine learning modeling.
    </p>
</div>
""", unsafe_allow_html=True)

# KPIs
kpis = get_kpis()
k1, k2, k3, k4, k5, k6 = st.columns(6)

def kpi_card(col, value, label, icon=""):
    col.markdown(
        f'<div class="kpi-card">'
        f'<div style="display:flex; justify-content:space-between; align-items:center;">'
        f'<span class="kpi-value">{value}</span>'
        f'<span style="font-size:1.5rem; opacity:0.85;">{icon}</span>'
        f'</div>'
        f'<div class="kpi-label">{label}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

kpi_card(k1, f"{kpis['total_users']:,}",    "USERS", "👥")
kpi_card(k2, f"{kpis['total_posts']:,}",    "POSTS", "📰")
kpi_card(k3, f"{kpis['total_likes']:,}",    "LIKES", "❤️")
kpi_card(k4, f"{kpis['total_comments']:,}", "COMMENTS", "💬")
kpi_card(k5, f"{kpis['total_shares']:,}",   "SHARES", "🔁")
kpi_card(k6, f"{kpis['avg_engagement']}%",  "AVG ENG", "⚡")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Analytics", "📰 Feed Explorer", "📈 Engagement Trends", "🤖 ML Predictor"])

# TAB 1 - ANALYTICS
with tab1:
    st.markdown('<h3 style="font-size:1.4rem;font-weight:700;margin-top:1.5rem;margin-bottom:1rem;">Top posts & active users</h3>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)

    with c1:
        df_top = get_top_liked_posts(10)
        df_top["post"] = df_top["post"].str[:42] + "..."
        fig = px.bar(df_top, x="likes", y="post", orientation="h",
                     title="TOP 10 LIKED POSTS", color="likes",
                     color_continuous_scale=["#001100", "#00ff41"])
        apply_theme(fig, yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        df_users = get_most_active_users(10)
        fig2 = px.bar(df_users, x="username", y=["posts", "likes", "comments"],
                      title="MOST ACTIVE USERS", barmode="group")
        apply_theme(fig2)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<h3 style="font-size:1.4rem;font-weight:700;margin-top:2rem;margin-bottom:1rem;">Hashtags & categories</h3>', unsafe_allow_html=True)
    c3, c4 = st.columns(2)

    with c3:
        df_tags = get_trending_hashtags(15)
        fig3 = px.treemap(df_tags, path=["tag"], values="count",
                          title="TRENDING HASHTAGS", color="count",
                          color_continuous_scale=["#002200", "#39ff14"])
        apply_theme(fig3, coloraxis_showscale=False)
        st.plotly_chart(fig3, use_container_width=True)

    with c4:
        df_cat = get_engagement_by_category()
        fig4 = go.Figure()
        for metric, color in [("likes", "#00ff41"), ("comments", "#00cc33"), ("shares", "#39ff14")]:
            fig4.add_trace(go.Bar(
                name=metric.upper(), x=df_cat["category"], y=df_cat[metric],
                marker_color=color,
                marker_line_color="rgba(0,255,65,0.08)",
                marker_line_width=1,
            ))
        fig4.update_layout(barmode="stack", title="ENGAGEMENT BY CATEGORY")
        apply_theme(fig4)
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown('<h3 style="font-size:1.4rem;font-weight:700;margin-top:2rem;margin-bottom:1rem;">Audience size vs engagement</h3>', unsafe_allow_html=True)
    df_eng = get_top_users_by_engagement()
    fig5 = px.scatter(df_eng, x="followers", y="eng_rate", size="total_likes",
                      color="eng_rate", text="username",
                      title="ENGAGEMENT RATE vs FOLLOWERS",
                      color_continuous_scale=["#001100", "#00ff41"], size_max=40)
    fig5.update_traces(textposition="top center", textfont=dict(color="#b8ffb4", size=10))
    apply_theme(fig5, coloraxis_showscale=False)
    st.plotly_chart(fig5, use_container_width=True)

# TAB 2 - FEED EXPLORER
with tab2:
    st.markdown('<h3 style="font-size:1.4rem;font-weight:700;margin-top:1.5rem;margin-bottom:0.5rem;">Social feed data</h3>', unsafe_allow_html=True)
    df_feed = get_feed(
        user=sel_user, hashtag=sel_hashtag,
        category=sel_category, date_from=date_from, date_to=date_to,
    )
    if df_feed.empty:
        st.info("No posts match the selected filters in the sidebar.")
    else:
        fa, fb, fc = st.columns(3)
        fa.metric("POSTS FOUND",  len(df_feed))
        fb.metric("TOTAL LIKES",  int(df_feed["likes"].sum()))
        fc.metric("TOTAL SHARES", int(df_feed["shares"].sum()))
        st.write(f"Displaying {len(df_feed)} records matching sidebar filters:")
        st.dataframe(
            df_feed.style.background_gradient(
                subset=["likes","comments","shares"], cmap="Greens"
            ).format({"eng_rate": "{:.2f}%"}),
            use_container_width=True, height=420,
        )
        cat_counts = df_feed.groupby("category")["likes"].sum().reset_index()
        fig_pie = px.pie(cat_counts, names="category", values="likes",
                         title="LIKES DISTRIBUTION BY CATEGORY",
                         color_discrete_sequence=["#00ff41", "#00cc33", "#39ff14",
                                                   "#7fff00", "#00ff88", "#33ff66"])
        fig_pie.update_traces(textfont_color="#000000", textfont_size=11)
        apply_theme(fig_pie)
        st.plotly_chart(fig_pie, use_container_width=True)

# TAB 3 - ENGAGEMENT TRENDS
with tab3:
    st.markdown('<h3 style="font-size:1.4rem;font-weight:700;margin-top:1.5rem;margin-bottom:1rem;">Engagement over time</h3>', unsafe_allow_html=True)
    df_time = get_engagement_over_time()
    if not df_time.empty:
        fig_line = go.Figure()
        for metric, color in [("likes", "#00ff41"), ("comments", "#00cc33"), ("shares", "#39ff14")]:
            fig_line.add_trace(go.Scatter(
                x=df_time["month"], y=df_time[metric], name=metric.upper(),
                mode="lines+markers",
                line=dict(color=color, width=2.5),
                marker=dict(size=6, color=color),
                fill="tozeroy",
                fillcolor="rgba(0, 255, 65, 0.04)",
            ))
        fig_line.update_layout(title="MONTHLY ENGAGEMENT TRENDS")
        apply_theme(fig_line)
        st.plotly_chart(fig_line, use_container_width=True)

    st.markdown('<h3 style="font-size:1.4rem;font-weight:700;margin-top:2rem;margin-bottom:1rem;">Post activity heatmap</h3>', unsafe_allow_html=True)
    df_heat = get_post_heatmap()
    if not df_heat.empty:
        pivot = df_heat.pivot_table(index="dow", columns="hour", values="count", fill_value=0)
        days  = ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"]
        pivot.index = [days[i] for i in pivot.index]
        fig_heat = px.imshow(pivot, title="POST ACTIVITY BY DAY & HOUR",
                             color_continuous_scale=["#020502", "#003300", "#00ff41"],
                             aspect="auto")
        fig_heat.update_layout(
            xaxis_title="HOUR OF DAY", yaxis_title="DAY OF WEEK",
            coloraxis_colorbar=dict(
                tickfont=dict(color="#00cc33"),
                title=dict(text="POSTS", font=dict(color="#00cc33")),
            ),
        )
        apply_theme(fig_heat)
        st.plotly_chart(fig_heat, use_container_width=True)

    st.markdown('<h3 style="font-size:1.4rem;font-weight:700;margin-top:2rem;margin-bottom:1rem;">Category performance radar</h3>', unsafe_allow_html=True)
    df_cat2 = get_engagement_by_category()
    fig_radar = go.Figure()
    categories = df_cat2["category"].tolist()
    for metric, color, fill in [
        ("likes",    "#00ff41", "rgba(0, 255, 65, 0.08)"),
        ("comments", "#00cc33", "rgba(0, 204, 51, 0.08)"),
        ("shares",   "#39ff14", "rgba(57, 255, 20, 0.08)"),
    ]:
        vals = df_cat2[metric].tolist()
        fig_radar.add_trace(go.Scatterpolar(
            r=vals + [vals[0]], theta=categories + [categories[0]],
            fill="toself", name=metric.upper(),
            line=dict(color=color, width=2),
            fillcolor=fill,
        ))
    fig_radar.update_layout(
        title="CATEGORY ENGAGEMENT RADAR",
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(
                visible=True,
                color="rgba(0, 255, 65, 0.1)",
                gridcolor="rgba(0, 255, 65, 0.05)",
                tickfont=dict(color="#00cc33"),
            ),
            angularaxis=dict(
                color="rgba(0, 255, 65, 0.15)",
                gridcolor="rgba(0, 255, 65, 0.05)",
                tickfont=dict(color="#00cc33"),
            ),
        ),
    )
    apply_theme(fig_radar)
    st.plotly_chart(fig_radar, use_container_width=True)

# TAB 4 - ML PREDICTOR
with tab4:
    st.markdown('<h3 style="font-size:1.4rem;font-weight:700;margin-top:1.5rem;margin-bottom:0.5rem;">Interactive engagement predictor</h3>', unsafe_allow_html=True)
    st.write("Tune parameters below to estimate a post's engagement score calculated by Random Forest & Gradient Boosting models.")

    if not os.path.exists(MODEL_PATH):
        with st.spinner("TRAINING MODEL..."):
            metrics = train_model()
        st.success(f"MODEL TRAINED | RF R2={metrics['rf']['r2']} | GB R2={metrics['gb']['r2']}")

    ml1, ml2 = st.columns([1, 1])

    with ml1:
        st.markdown('<p style="font-size:1rem;font-weight:700;color:var(--text-primary);margin-bottom:1rem;">INPUT PARAMETERS</p>', unsafe_allow_html=True)
        p_length   = st.slider("POST LENGTH (CHARS)", 10, 500, 120, step=10)
        p_hashtags = st.slider("HASHTAG COUNT",        0,  20,   4)
        p_likes    = st.slider("LIKES",                0, 500,  50)
        p_comments = st.slider("COMMENTS",             0, 200,  15)
        p_shares   = st.slider("SHARES",               0, 150,  10)
        p_hour     = st.slider("POST HOUR OF DAY",      0,  23,  12)
        p_dow      = st.slider("DAY OF WEEK (0=SUN, 6=SAT)",   0,   6,   2)

    with ml2:
        st.markdown('<p style="font-size:1rem;font-weight:700;color:var(--text-primary);margin-bottom:1rem;">PREDICTION REAL-TIME OUTPUT</p>', unsafe_allow_html=True)
        score = predict_engagement(p_length, p_hashtags, p_likes, p_comments, p_shares, p_hour, p_dow)

        if score >= 70:
            badge, msg, clr = "VIRAL SIGNAL",  "This post has exceptional engagement potential and will likely go viral!", "#00ff41"
        elif score >= 40:
            badge, msg, clr = "GOOD SIGNAL",     "Strong engagement parameters. Highly favorable reach expected.",      "#39ff14"
        elif score >= 15:
            badge, msg, clr = "AVERAGE SIGNAL",  "Moderate reach predicted. Consider adding more hashtags or media.",  "#00cc33"
        else:
            badge, msg, clr = "WEAK SIGNAL",     "Low engagement score. Try increasing length or positive interactions.", "#005a0b"

        st.markdown(
            f'<div class="pred-box">'
            f'<div class="pred-label">Predicted Engagement Score</div>'
            f'<div class="pred-score">{score:.1f}</div>'
            f'<span style="font-size:0.95rem;font-weight:700;color:{clr};padding:6px 14px;background:{clr}15;border-radius:20px;border:1px solid {clr}30;letter-spacing:0.5px;">⚡ {badge}</span>'
            f'<p style="color:var(--text-secondary);margin-top:1.5rem;font-size:0.88rem;line-height:1.5;">{msg}</p>'
            f'</div>',
            unsafe_allow_html=True,
        )

        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            title=dict(text="ENGAGEMENT RATIO", font=dict(color="#00cc33", size=13)),
            number=dict(font=dict(color="#00ff41", size=38)),
            gauge=dict(
                axis=dict(range=[0, 100],
                          tickcolor="rgba(0, 255, 65, 0.2)",
                          tickfont=dict(color="#00cc33")),
                bar=dict(color="#00ff41"),
                bgcolor="rgba(2, 12, 3, 0.6)",
                bordercolor="rgba(0, 255, 65, 0.15)",
                steps=[
                    dict(range=[0,  15], color="rgba(0, 90, 11, 0.1)"),
                    dict(range=[15, 40], color="rgba(0, 204, 51, 0.1)"),
                    dict(range=[40, 70], color="rgba(57, 255, 20, 0.1)"),
                    dict(range=[70,100], color="rgba(0, 255, 65, 0.15)"),
                ],
                threshold=dict(line=dict(color="#39ff14", width=3), value=score),
            ),
        ))
        apply_theme(fig_gauge, height=220)
        st.plotly_chart(fig_gauge, use_container_width=True)

        fi = get_feature_importance()
        fi_df = pd.DataFrame({"Feature": list(fi.keys()), "Importance": list(fi.values())})
        fi_df = fi_df.sort_values("Importance", ascending=True)
        fig_fi = px.bar(fi_df, x="Importance", y="Feature", orientation="h",
                        title="MODEL FEATURE IMPORTANCE", color="Importance",
                        color_continuous_scale=["#003300", "#00ff41"])
        apply_theme(fig_fi, height=220, coloraxis_showscale=False)
        st.plotly_chart(fig_fi, use_container_width=True)

# Footer
st.markdown("---")
st.markdown(
    '<div style="text-align: center; color: var(--text-secondary); font-size: 0.85rem; margin-top: 1rem; margin-bottom: 1rem;">'
    'SocialVerse Dash · Powered by Python · Streamlit · SQLite · Scikit-Learn'
    '</div>',
    unsafe_allow_html=True
)

