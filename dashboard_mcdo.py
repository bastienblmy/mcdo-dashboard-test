import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

st.set_page_config(page_title="Dashboard McDo", page_icon="🍔", layout="wide")

# ── MOT DE PASSE ──────────────────────────────────────────────────────────────
def check_password():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if not st.session_state.authenticated:
        st.markdown("# 🍔 Dashboard McDo")
        st.markdown("---")
        pwd = st.text_input("🔒 Mot de passe", type="password")
        if st.button("Connexion"):
            if pwd == st.secrets["PASSWORD"]:
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Mot de passe incorrect ❌")
        st.stop()

check_password()

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #0f0f0f; }
    .block-container { padding-top: 1.5rem; }
    .kpi-card {
        background: linear-gradient(135deg, #1a1a1a, #2a2a2a);
        border: 1px solid #333;
        border-radius: 12px;
        padding: 18px 20px;
        text-align: center;
        margin-bottom: 10px;
    }
    .kpi-card-green {
        background: linear-gradient(135deg, #0d2e1a, #1a4a2a);
        border: 1px solid #27ae60;
        border-radius: 12px;
        padding: 18px 20px;
        text-align: center;
        margin-bottom: 10px;
    }
    .kpi-card-red {
        background: linear-gradient(135deg, #2e0d0d, #4a1a1a);
        border: 1px solid #e74c3c;
        border-radius: 12px;
        padding: 18px 20px;
        text-align: center;
        margin-bottom: 10px;
    }
    .kpi-label { color: #888; font-size: 12px; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px; }
    .kpi-value { color: #fff; font-size: 26px; font-weight: 700; }
    .kpi-sub   { color: #aaa; font-size: 13px; margin-top: 4px; }
    .kpi-delta-pos { color: #27ae60; font-size: 13px; margin-top: 4px; }
    .kpi-delta-neg { color: #e74c3c; font-size: 13px; margin-top: 4px; }
    h1 { color: #ffcc00 !important; }
    h2, h3 { color: #fff !important; }
    .stSelectbox label, .stMultiSelect label { color: #aaa !important; }
</style>
""", unsafe_allow_html=True)

# ── DONNÉES VENTES ─────────────────────────────────────────────────────────────
MOIS_ORDER = ["JANVIER","FEVRIER","MARS","AVRIL","MAI","JUIN",
              "JUILLET","AOUT","SEPTEMBRE","OCTOBRE","NOVEMBRE","DECEMBRE"]

@st.cache_data
def load_data():
    raw = {
        "Année": [2026,2026,2026,2026,2025,2025,2025,2025,2025,2025,2025,2025,2025,2025,2025],
        "Mois":  ["AVRIL","MARS","FEVRIER","JANVIER","DECEMBRE","NOVEMBRE","OCTOBRE","SEPTEMBRE",
                  "AOUT","JUILLET","JUIN","MAI","AVRIL","MARS","FEVRIER"],
        "CA NET":         [538016,520065,474560,545775,570400,532348,587413,523154,572696,588856,534011,566915,579445,546499,493471],
        "MARGE QCR":      [429079,414864,376866,433537,451348,419900,463070,410841,451020,462406,421274,445666,456404,431286,388217],
        "% MARGE QCR":    [0.7975,0.7977,0.7941,0.7944,0.7913,0.7888,0.7883,0.7853,0.7875,0.7853,0.7889,0.7861,0.7877,0.7892,0.7867],
        "REPAS EMPLOYES": [1998,2218,2108,2315,2259,2201,2045,1768,1993,2278,2290,2299,2275,2258,1585],
        "% REPAS EMPLOYE":[0.003714,0.004265,0.004442,0.004242,0.003960,0.004135,0.003481,0.003380,0.003480,0.003869,0.004288,0.004055,0.003926,0.004132,0.003212],
        "PERTES":         [3533,3979,3818,4688,4890,4850,4504,5416,4027,4018,3628,3318,3360,3692,3161],
        "% PERTES":       [0.006567,0.007651,0.008045,0.008590,0.008573,0.009111,0.007668,0.010353,0.007032,0.006823,0.006794,0.005853,0.005799,0.006756,0.006406],
        "BULK":           [7875,7951,6933,8030,8944,8410,9143,8424,8890,9024,8031,9306,8937,8462,8367],
        "% BULK":         [0.014637,0.015288,0.014609,0.014713,0.015680,0.015798,0.015565,0.016102,0.015523,0.015325,0.015039,0.016415,0.015423,0.015484,0.016955],
        "ECART":          [6734,7756,4930,6767,7324,7169,7688,6557,5913,13021,6910,8677,7649,8189,8564],
        "% ECART":        [0.012516,0.014914,0.010389,0.012399,0.012840,0.013467,0.013088,0.012534,0.010325,0.022112,0.012940,0.015306,0.013201,0.014984,0.017355],
        "MARGE BRUT":     [405403,390445,357091,409210,425056,394336,436300,385792,426727,429604,396732,418333,430438,405275,364727],
        "% MARGE BRUT":   [0.753515,0.750762,0.752468,0.749778,0.745189,0.740749,0.742748,0.737435,0.745120,0.729557,0.742929,0.737911,0.742845,0.741584,0.739105],
    }
    df = pd.DataFrame(raw)
    df["Mois_num"] = df["Mois"].map({m: i+1 for i, m in enumerate(MOIS_ORDER)})
    df = df.sort_values(["Année","Mois_num"]).reset_index(drop=True)
    df["Période"] = df["Mois"] + " " + df["Année"].astype(str)
    return df

@st.cache_data
def load_poly():
    postes = ["UHC","FCN","VIANDES","PDC","CAISSE","FRITES","PASS DRIVE","VERIF","B/D","SAT"]
    taux_poste = {
        "UHC": 0.800, "FCN": 0.831, "VIANDES": 0.769, "PDC": 0.769,
        "CAISSE": 0.938, "FRITES": 0.708, "PASS DRIVE": 0.769,
        "VERIF": 0.723, "B/D": 0.754, "SAT": 0.954
    }
    data_eq = [
        [1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,0,1,1,1,1],[0,0,0,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],
        [0,0,0,1,1,1,1,1,1,1],[1,1,1,0,1,0,0,0,0,1],[1,0,0,0,1,0,0,0,0,1],
        [1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],[0,0,0,1,1,0,1,1,1,1],
        [1,1,1,0,1,0,1,0,1,0],[0,0,0,1,1,1,1,1,1,1],[0,0,0,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],
        [0,0,0,1,1,1,1,1,1,1],[1,1,1,0,1,0,0,0,0,1],[1,1,1,0,0,1,0,0,0,0],
        [1,1,1,1,1,1,1,1,1,1],[0,0,0,0,0,0,0,0,0,1],[1,1,1,1,1,1,1,1,1,1],
        [1,1,1,0,1,0,0,0,0,1],[1,1,1,1,1,0,1,0,0,1],[1,1,1,0,1,0,0,0,0,1],
        [1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],
        [0,0,0,1,1,1,1,1,0,1],[1,1,1,1,1,1,0,0,1,1],[1,0,1,0,1,0,0,0,0,1],
        [1,1,1,1,1,1,1,1,1,1],[1,0,0,0,1,0,0,0,0,1],[1,1,1,0,1,0,0,0,0,1],
        [1,1,1,0,1,0,0,0,0,1],[1,1,1,0,1,0,0,0,0,1],[1,1,1,1,1,1,1,1,1,1],
        [1,1,1,1,1,0,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],
        [0,0,0,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],
        [1,1,0,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],
        [1,1,1,1,1,0,1,0,1,1],[0,0,0,0,0,0,0,0,0,1],[1,1,1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],[0,0,0,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1,1,1],[1,1,1,1,1,1,1,1,1,1],
    ]
    df_eq = pd.DataFrame(data_eq, columns=postes)
    taux_eq = df_eq.mean(axis=1).tolist()
    return postes, taux_poste, taux_eq, len(data_eq)

@st.cache_data
def load_service():
    raw = {
        "ANNEE": [
            2025,2025,2025,2025,2025,2025,2025,2025,2025,2025,2025,2025,
            2026,2026,2026,2026,2026
        ],
        "MOIS": [
            "janvier","février","mars","avril","mai","juin",
            "juillet","août","septembre","octobre","novembre","décembre",
            "janvier","février","mars","avril","mai"
        ],
        "R2P (Comptoir)": [
            185,178,192,198,205,215,228,232,210,195,188,220,
            182,175,189,196,203
        ],
        "OEPE (Drive)": [
            242,235,251,258,267,278,295,301,272,254,246,285,
            238,231,247,255,264
        ],
    }
    df = pd.DataFrame(raw)
    mois_map = {
        'janvier':'01','février':'02','mars':'03','avril':'04',
        'mai':'05','juin':'06','juillet':'07','août':'08',
        'septembre':'09','octobre':'10','novembre':'11','décembre':'12'
    }
    df['mois_num'] = df['MOIS'].map(mois_map)
    df['periode']  = df['ANNEE'].astype(str) + '-' + df['mois_num'].astype(str) + ' ' + df['MOIS'].str.capitalize()
    return df

# ── HEADER ─────────────────────────────────────────────────────────────────────
st.markdown("# 🍔 Dashboard McDo — Analyse des Performances")
st.markdown("---")

tab1, tab2, tab3 = st.tabs(["📊 Performances & Ventes", "🕸️ Polyvalence Équipes", "🎯 Pôle Service"])

# ═══════════════════════════════════════════════════════════════════════════════
# ONGLET 1 — PERFORMANCES
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    df = load_data()
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        annees = sorted(df["Année"].unique())
        selected_annees = st.multiselect("Années", annees, default=annees)
    with col_f2:
        mois_dispo = [m for m in MOIS_ORDER if m in df["Mois"].values]
        selected_mois = st.multiselect("Mois", mois_dispo, default=mois_dispo)

    df_f = df[df["Année"].isin(selected_annees) & df["Mois"].isin(selected_mois)]
    if df_f.empty:
        st.warning("Aucune donnée pour cette sélection.")
        st.stop()

    def kpi_card(label, value, delta=None, fmt="€", style="kpi-card"):
        if fmt == "€":
            val_str = f"{value:,.0f} €".replace(",", " ")
        elif fmt == "%":
            val_str = f"{value*100:.2f} %"
        else:
            val_str = f"{value:,.0f}".replace(",", " ")
        delta_html = ""
        if delta is not None:
            arrow = "▲" if delta >= 0 else "▼"
            cls = "kpi-delta-pos" if delta >= 0 else "kpi-delta-neg"
            delta_html = f'<div class="{cls}">{arrow} {abs(delta)*100:.1f}% vs période préc.</div>'
        return f'<div class="{style}"><div class="kpi-label">{label}</div><div class="kpi-value">{val_str}</div>{delta_html}</div>'

    def compute_delta(col):
        if len(df_f) < 2:
            return None
        last, prev = df_f.iloc[-1][col], df_f.iloc[-2][col]
        return (last - prev) / prev if prev != 0 else None

    st.markdown("### 📊 KPI Clés")
    cols = st.columns(5)
    kpis = [
        ("CA NET Total",      df_f["CA NET"].sum(),        None,                          "€"),
        ("Marge QCR Moy.",    df_f["% MARGE QCR"].mean(),  compute_delta("% MARGE QCR"),  "%"),
        ("Marge Brute Moy.",  df_f["% MARGE BRUT"].mean(), compute_delta("% MARGE BRUT"), "%"),
        ("Pertes Totales",    df_f["PERTES"].sum(),         None,                          "€"),
        ("Écart Total",       df_f["ECART"].sum(),          None,                          "€"),
    ]
    for i, (label, value, delta, fmt) in enumerate(kpis):
        with cols[i]:
            st.markdown(kpi_card(label, value, delta, fmt), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 📈 Évolution du CA NET")
        fig = px.bar(df_f, x="Période", y="CA NET", color="Année",
                     color_discrete_map={2025:"#ffcc00", 2026:"#ff6600"})
        fig.update_traces(marker_line_width=0)
        fig.add_scatter(x=df_f["Période"], y=df_f["CA NET"], mode="lines+markers",
                        line=dict(color="white", width=2), marker=dict(size=6), name="Tendance")
        fig.update_layout(paper_bgcolor="#1a1a1a", plot_bgcolor="#1a1a1a", font_color="#ccc",
                          legend=dict(bgcolor="#1a1a1a"), xaxis=dict(tickangle=45, gridcolor="#333"),
                          yaxis=dict(gridcolor="#333"), margin=dict(t=20, b=80), height=320)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### 💰 Marges mensuelles (%)")
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=df_f["Période"], y=df_f["% MARGE QCR"]*100,
                                  name="Marge QCR", line=dict(color="#ffcc00", width=2.5), mode="lines+markers"))
        fig2.add_trace(go.Scatter(x=df_f["Période"], y=df_f["% MARGE BRUT"]*100,
                                  name="Marge Brute", line=dict(color="#27ae60", width=2.5), mode="lines+markers"))
        fig2.update_layout(paper_bgcolor="#1a1a1a", plot_bgcolor="#1a1a1a", font_color="#ccc",
                           legend=dict(bgcolor="#1a1a1a"), xaxis=dict(tickangle=45, gridcolor="#333"),
                           yaxis=dict(gridcolor="#333", ticksuffix="%"), margin=dict(t=20, b=80), height=320)
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.markdown("#### 🗑️ Pertes & Écarts (€)")
        fig3 = go.Figure()
        fig3.add_trace(go.Bar(x=df_f["Période"], y=df_f["PERTES"], name="Pertes", marker_color="#e74c3c"))
        fig3.add_trace(go.Bar(x=df_f["Période"], y=df_f["ECART"],  name="Écart",  marker_color="#e67e22"))
        fig3.update_layout(barmode="group", paper_bgcolor="#1a1a1a", plot_bgcolor="#1a1a1a",
                           font_color="#ccc", legend=dict(bgcolor="#1a1a1a"),
                           xaxis=dict(tickangle=45, gridcolor="#333"), yaxis=dict(gridcolor="#333"),
                           margin=dict(t=20, b=80), height=320)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.markdown("#### 🍽️ Repas Employés & Bulk (€)")
        fig4 = go.Figure()
        fig4.add_trace(go.Bar(x=df_f["Période"], y=df_f["REPAS EMPLOYES"], name="Repas Employés", marker_color="#3498db"))
        fig4.add_trace(go.Bar(x=df_f["Période"], y=df_f["BULK"],           name="Bulk",           marker_color="#9b59b6"))
        fig4.update_layout(barmode="group", paper_bgcolor="#1a1a1a", plot_bgcolor="#1a1a1a",
                           font_color="#ccc", legend=dict(bgcolor="#1a1a1a"),
                           xaxis=dict(tickangle=45, gridcolor="#333"), yaxis=dict(gridcolor="#333"),
                           margin=dict(t=20, b=80), height=320)
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("#### 🎯 Radar — Comparaison des coûts moyens par année (%)")
    categories = ["% MARGE QCR","% REPAS EMPLOYE","% PERTES","% BULK","% ECART","% MARGE BRUT"]
    labels_r   = ["Marge QCR","Repas Emp.","Pertes","Bulk","Écart","Marge Brute"]
    colors_r   = ["#ffcc00","#ff6600","#27ae60","#3498db"]
    fig5 = go.Figure()
    for i, annee in enumerate(selected_annees):
        sub  = df_f[df_f["Année"] == annee]
        vals = [sub[c].mean()*100 for c in categories]
        vals.append(vals[0])
        fig5.add_trace(go.Scatterpolar(r=vals, theta=labels_r+[labels_r[0]], fill="toself",
                                       name=str(annee), line=dict(color=colors_r[i % len(colors_r)])))
    fig5.update_layout(polar=dict(bgcolor="#1a1a1a",
                                  radialaxis=dict(visible=True, gridcolor="#444", color="#888"),
                                  angularaxis=dict(gridcolor="#444", color="#ccc")),
                       paper_bgcolor="#1a1a1a", font_color="#ccc",
                       legend=dict(bgcolor="#1a1a1a"), margin=dict(t=30, b=30), height=380)
    st.plotly_chart(fig5, use_container_width=True)

    st.markdown("#### 📋 Tableau récapitulatif")
    df_display = df_f[["Année","Mois","CA NET","MARGE QCR","% MARGE QCR",
                        "PERTES","% PERTES","ECART","% ECART","MARGE BRUT","% MARGE BRUT"]].copy()
    for col in ["% MARGE QCR","% PERTES","% ECART","% MARGE BRUT"]:
        df_display[col] = (df_display[col]*100).map("{:.2f}%".format)
    for col in ["CA NET","MARGE QCR","PERTES","ECART","MARGE BRUT"]:
        df_display[col] = df_display[col].map("{:,.0f} €".format)
    st.dataframe(df_display.reset_index(drop=True), use_container_width=True, height=350)

# ═══════════════════════════════════════════════════════════════════════════════
# ONGLET 2 — POLYVALENCE
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    postes, taux_poste, taux_eq, nb_eq = load_poly()

    st.markdown("### 🕸️ Polyvalence des Équipes")
    st.markdown("<br>", unsafe_allow_html=True)

    taux_general = np.mean(taux_eq)
    poste_max    = max(taux_poste, key=taux_poste.get)
    poste_min    = min(taux_poste, key=taux_poste.get)
    nb_100       = sum(1 for t in taux_eq if t >= 0.999)

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-label">Équipiers</div>
            <div class="kpi-value">{nb_eq}</div>
            <div class="kpi-sub">effectif total</div>
        </div>""", unsafe_allow_html=True)
    with k2:
        c = "kpi-card-green" if taux_general >= 0.80 else "kpi-card-red"
        st.markdown(f"""<div class="{c}">
            <div class="kpi-label">Polyvalence Générale</div>
            <div class="kpi-value">{taux_general*100:.1f}%</div>
            <div class="kpi-sub">moyenne équipe</div>
        </div>""", unsafe_allow_html=True)
    with k3:
        st.markdown(f"""<div class="kpi-card-green">
            <div class="kpi-label">Poste le + Maîtrisé</div>
            <div class="kpi-value">{poste_max}</div>
            <div class="kpi-sub">{taux_poste[poste_max]*100:.1f}% de maîtrise</div>
        </div>""", unsafe_allow_html=True)
    with k4:
        st.markdown(f"""<div class="kpi-card-red">
            <div class="kpi-label">Poste le - Maîtrisé</div>
            <div class="kpi-value">{poste_min}</div>
            <div class="kpi-sub">{taux_poste[poste_min]*100:.1f}% de maîtrise</div>
        </div>""", unsafe_allow_html=True)
    with k5:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-label">Polyvalents 100%</div>
            <div class="kpi-value">{nb_100}</div>
            <div class="kpi-sub">maîtrisent tous les postes</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_r, col_b = st.columns([3, 2])
    with col_r:
        st.markdown("#### 🕸️ Taux de maîtrise par poste")
        vals_r   = [taux_poste[p]*100 for p in postes]
        vals_rc  = vals_r + [vals_r[0]]
        postes_c = postes + [postes[0]]
        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=[80]*len(postes_c), theta=postes_c, fill="toself",
            name="Objectif 80%", fillcolor="rgba(255,204,0,0.07)",
            line=dict(color="#ffcc00", width=1, dash="dash")
        ))
        fig_radar.add_trace(go.Scatterpolar(
            r=vals_rc, theta=postes_c, fill="toself",
            name="Taux actuel", fillcolor="rgba(39,174,96,0.25)",
            line=dict(color="#27ae60", width=2.5),
            marker=dict(size=7, color="#27ae60")
        ))
        fig_radar.update_layout(
            polar=dict(
                bgcolor="#1a1a1a",
                radialaxis=dict(visible=True, range=[0,100], gridcolor="#444",
                                color="#888", ticksuffix="%", tickfont=dict(size=10)),
                angularaxis=dict(gridcolor="#333", color="#ccc", tickfont=dict(size=12))
            ),
            paper_bgcolor="#1a1a1a", font_color="#ccc",
            legend=dict(bgcolor="#1a1a1a", x=0.85, y=1.1),
            margin=dict(t=40, b=40, l=60, r=60), height=460
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    with col_b:
        st.markdown("#### 📊 Classement des postes")
        postes_sorted = sorted(taux_poste.items(), key=lambda x: x[1], reverse=True)
        labels_s   = [p for p, _ in postes_sorted]
        vals_s     = [v*100 for _, v in postes_sorted]
        bar_colors = ["#27ae60" if v >= 80 else "#e67e22" if v >= 70 else "#e74c3c" for v in vals_s]
        fig_bar = go.Figure(go.Bar(
            x=vals_s, y=labels_s, orientation="h",
            marker_color=bar_colors,
            text=[f"{v:.1f}%" for v in vals_s],
            textposition="outside", textfont=dict(color="#ccc", size=12)
        ))
        fig_bar.add_vline(x=80, line_dash="dash", line_color="#ffcc00",
                          annotation_text="Objectif 80%", annotation_font_color="#ffcc00")
        fig_bar.update_layout(
            paper_bgcolor="#1a1a1a", plot_bgcolor="#1a1a1a", font_color="#ccc",
            xaxis=dict(range=[0,115], gridcolor="#333", ticksuffix="%"),
            yaxis=dict(gridcolor="#333"),
            margin=dict(t=20, b=20, l=10, r=60), height=460, showlegend=False
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("#### 📉 Distribution de la polyvalence des équipiers")
    bins     = [0, 0.30, 0.50, 0.70, 0.90, 1.01]
    labels_b = ["< 30%", "30–50%", "50–70%", "70–90%", "≥ 90%"]
    colors_b = ["#e74c3c","#e67e22","#f39c12","#3498db","#27ae60"]
    counts   = pd.cut(taux_eq, bins=bins, labels=labels_b, right=False).value_counts().reindex(labels_b)
    fig_dist = go.Figure(go.Bar(
        x=labels_b, y=counts.values, marker_color=colors_b,
        text=counts.values, textposition="outside", textfont=dict(color="#ccc", size=13)
    ))
    fig_dist.update_layout(
        paper_bgcolor="#1a1a1a", plot_bgcolor="#1a1a1a", font_color="#ccc",
        xaxis=dict(gridcolor="#333"), yaxis=dict(gridcolor="#333", title="Nb équipiers"),
        margin=dict(t=20, b=20), height=280, showlegend=False
    )
    st.plotly_chart(fig_dist, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# ONGLET 3 — PÔLE SERVICE
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    df_s = load_service()

    st.markdown("### 🎯 Pôle Service — Temps de service")
    st.markdown("<br>", unsafe_allow_html=True)

    annees_s         = sorted(df_s['ANNEE'].unique())
    selected_annee_s = st.selectbox("Filtrer par année", ["Toutes"] + [str(a) for a in annees_s])
    if selected_annee_s != "Toutes":
        df_s = df_s[df_s['ANNEE'] == int(selected_annee_s)].copy()
    else:
        df_s = df_s.copy()

    OBJ_R2P  = 180
    OBJ_OEPE = 240

    r2p_moy  = df_s['R2P (Comptoir)'].mean()
    oepe_moy = df_s['OEPE (Drive)'].mean()
    r2p_min  = df_s['R2P (Comptoir)'].min()
    oepe_min = df_s['OEPE (Drive)'].min()
    r2p_max  = df_s['R2P (Comptoir)'].max()
    oepe_max = df_s['OEPE (Drive)'].max()

    c_r2p  = "kpi-card-green" if r2p_moy  <= OBJ_R2P  else "kpi-card-red"
    c_oepe = "kpi-card-green" if oepe_moy <= OBJ_OEPE else "kpi-card-red"

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        delta_r2p = r2p_moy - OBJ_R2P
        arrow = "▲" if delta_r2p > 0 else "▼"
        cls   = "kpi-delta-neg" if delta_r2p > 0 else "kpi-delta-pos"
        st.markdown(f"""<div class="{c_r2p}">
            <div class="kpi-label">⏱️ R2P Moyen (Comptoir)</div>
            <div class="kpi-value">{r2p_moy:.0f} s</div>
            <div class="{cls}">{arrow} {abs(delta_r2p):.0f} s vs objectif {OBJ_R2P}s</div>
        </div>""", unsafe_allow_html=True)
    with k2:
        delta_oepe = oepe_moy - OBJ_OEPE
        arrow = "▲" if delta_oepe > 0 else "▼"
        cls   = "kpi-delta-neg" if delta_oepe > 0 else "kpi-delta-pos"
        st.markdown(f"""<div class="{c_oepe}">
            <div class="kpi-label">🚗 OEPE Moyen (Drive)</div>
            <div class="kpi-value">{oepe_moy:.0f} s</div>
            <div class="{cls}">{arrow} {abs(delta_oepe):.0f} s vs objectif {OBJ_OEPE}s</div>
        </div>""", unsafe_allow_html=True)
    with k3:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-label">📉 Meilleur mois Comptoir</div>
            <div class="kpi-value">{r2p_min:.0f} s</div>
            <div class="kpi-sub">pire : {r2p_max:.0f} s</div>
        </div>""", unsafe_allow_html=True)
    with k4:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-label">📉 Meilleur mois Drive</div>
            <div class="kpi-value">{oepe_min:.0f} s</div>
            <div class="kpi-sub">pire : {oepe_max:.0f} s</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("#### 📈 Évolution des temps de service")
    fig_s1 = go.Figure()
    fig_s1.add_trace(go.Scatter(
        x=df_s['periode'], y=df_s['R2P (Comptoir)'],
        name='R2P Comptoir', mode='lines+markers',
        line=dict(color='#ffcc00', width=2.5), marker=dict(size=7)
    ))
    fig_s1.add_trace(go.Scatter(
        x=df_s['periode'], y=df_s['OEPE (Drive)'],
        name='OEPE Drive', mode='lines+markers',
        line=dict(color='#3498db', width=2.5), marker=dict(size=7)
    ))
    fig_s1.add_hline(y=OBJ_R2P,  line_dash="dot", line_color="#ffcc00",
                     annotation_text=f"Objectif Comptoir {OBJ_R2P}s",
                     annotation_font_color="#ffcc00")
    fig_s1.add_hline(y=OBJ_OEPE, line_dash="dot", line_color="#3498db",
                     annotation_text=f"Objectif Drive {OBJ_OEPE}s",
                     annotation_font_color="#3498db")
    fig_s1.update_layout(
        paper_bgcolor="#1a1a1a", plot_bgcolor="#1a1a1a", font_color="#ccc",
        legend=dict(bgcolor="#1a1a1a", orientation="h"),
        xaxis=dict(tickangle=-45, gridcolor="#333"),
        yaxis=dict(gridcolor="#333", title="Secondes"),
        margin=dict(t=30, b=80), height=360
    )
    st.plotly_chart(fig_s1, use_container_width=True)

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.markdown("#### 📊 Comptoir vs Drive par mois")
        fig_s2 = go.Figure()
        fig_s2.add_trace(go.Bar(x=df_s['MOIS'], y=df_s['R2P (Comptoir)'],
                                name='R2P Comptoir', marker_color='#ffcc00'))
        fig_s2.add_trace(go.Bar(x=df_s['MOIS'], y=df_s['OEPE (Drive)'],
                                name='OEPE Drive', marker_color='#3498db'))
        fig_s2.add_hline(y=OBJ_R2P,  line_dash="dot", line_color="#ffcc00", line_width=1)
        fig_s2.add_hline(y=OBJ_OEPE, line_dash="dot", line_color="#3498db", line_width=1)
        fig_s2.update_layout(
            barmode='group', paper_bgcolor="#1a1a1a", plot_bgcolor="#1a1a1a",
            font_color="#ccc", legend=dict(bgcolor="#1a1a1a"),
            xaxis=dict(tickangle=-45, gridcolor="#333"), yaxis=dict(gridcolor="#333"),
            margin=dict(t=20, b=80), height=320
        )
        st.plotly_chart(fig_s2, use_container_width=True)

    with col_s2:
        st.markdown("#### 🎯 Écart vs objectifs par mois")
        df_s['ecart_r2p']  = df_s['R2P (Comptoir)'] - OBJ_R2P
        df_s['ecart_oepe'] = df_s['OEPE (Drive)']   - OBJ_OEPE
        fig_s3 = go.Figure()
        fig_s3.add_trace(go.Bar(
            x=df_s['MOIS'], y=df_s['ecart_r2p'], name='Écart R2P',
            marker_color=['#27ae60' if v <= 0 else '#e74c3c' for v in df_s['ecart_r2p']]
        ))
        fig_s3.add_trace(go.Bar(
            x=df_s['MOIS'], y=df_s['ecart_oepe'], name='Écart OEPE',
            marker_color=['#27ae60' if v <= 0 else '#e74c3c' for v in df_s['ecart_oepe']]
        ))
        fig_s3.add_hline(y=0, line_color="#fff", line_width=1)
        fig_s3.update_layout(
            barmode='group', paper_bgcolor="#1a1a1a", plot_bgcolor="#1a1a1a",
            font_color="#ccc", legend=dict(bgcolor="#1a1a1a"),
            xaxis=dict(tickangle=-45, gridcolor="#333"),
            yaxis=dict(gridcolor="#333", title="Écart (s)"),
            margin=dict(t=20, b=80), height=320
        )
        st.plotly_chart(fig_s3, use_container_width=True)

    st.markdown("#### 📋 Détail par mois")
    df_display_s = df_s[['ANNEE','MOIS','R2P (Comptoir)','OEPE (Drive)','ecart_r2p','ecart_oepe']].copy()
    df_display_s.columns = ['Année','Mois','R2P Comptoir (s)','OEPE Drive (s)','Écart R2P vs obj','Écart OEPE vs obj']
    st.dataframe(df_display_s.reset_index(drop=True), use_container_width=True, hide_index=True)

# ── FOOTER ─────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("<center style='color:#555;font-size:12px'>Dashboard McDo · Données 2025–2026</center>", unsafe_allow_html=True)
