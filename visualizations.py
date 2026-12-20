import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

FEATURES = ["dokter_spesialis", "dokter", "dokter_gigi", "dokter_gigi_spesialis"]
LABELS = {
    "dokter_spesialis": "Dokter Spesialis",
    "dokter": "Dokter Umum",
    "dokter_gigi": "Dokter Gigi",
    "dokter_gigi_spesialis": "Dokter Gigi Spesialis",
}
PALETTE = ["#159A91", "#E3A64B", "#527DA8", "#8C79B8", "#D47777"]

def base_layout(fig, height=350):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=18, r=18, t=28, b=18),
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#34495E", size=15),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend_title_text="",
        legend=dict(font=dict(color="#263B50", size=14)),
        hoverlabel=dict(bgcolor="#14283F", font_color="white", font_size=14),
    )
    # Paksa warna teks sumbu agar tetap kontras pada semua tema Streamlit.
    axis_text = dict(color="#263B50", size=14, family="Plus Jakarta Sans, sans-serif")
    axis_title = dict(color="#14283F", size=16, family="Plus Jakarta Sans, sans-serif")
    fig.update_xaxes(
        showgrid=False, linecolor="#C8D4DF", ticks="outside", tickcolor="#AEBECD",
        tickfont=axis_text, title_font=axis_title, automargin=True
    )
    fig.update_yaxes(
        gridcolor="#E1E8EF", zeroline=False, ticks="outside", tickcolor="#AEBECD",
        tickfont=axis_text, title_font=axis_title, automargin=True
    )
    fig.update_annotations(font=dict(color="#14283F", size=15, family="Plus Jakarta Sans, sans-serif"))
    return fig

def make_year_chart(df):
    data = df.groupby("tahun").size().reset_index(name="Jumlah observasi")
    data["Tahun"] = data["tahun"].astype(str)
    fig = px.bar(
        data, x="Tahun", y="Jumlah observasi", text="Jumlah observasi",
        color_discrete_sequence=["#159A91"],
        labels={"Tahun":"Tahun pengamatan","Jumlah observasi":"Jumlah observasi"},
        hover_data={"tahun":False,"Tahun":True}
    )
    fig.update_traces(
        textposition="outside", textfont=dict(color="#14283F", size=14), marker_line_width=0,
        marker=dict(cornerradius=7),
        hovertemplate="<b>%{x}</b><br>%{y:,} observasi<extra></extra>"
    )
    fig.update_layout(showlegend=False, yaxis_title="Jumlah observasi", xaxis_title="")
    return base_layout(fig, 370)

def make_staff_chart(df):
    totals = df[FEATURES].sum().rename(index=LABELS).reset_index()
    totals.columns = ["Kategori tenaga medis", "Jumlah"]
    totals = totals.sort_values("Jumlah", ascending=True)
    fig = px.bar(
        totals, x="Jumlah", y="Kategori tenaga medis", orientation="h",
        text="Jumlah", color="Kategori tenaga medis",
        color_discrete_sequence=PALETTE
    )
    fig.update_traces(
        texttemplate="%{text:,}", textposition="outside",
        textfont=dict(color="#14283F", size=14), marker_line_width=0,
        hovertemplate="<b>%{y}</b><br>Jumlah: %{x:,}<extra></extra>"
    )
    fig.update_layout(
        showlegend=False, xaxis_title="Jumlah tenaga medis",
        yaxis_title="", bargap=.42
    )
    return base_layout(fig, 370)

def make_cluster_distribution(df):
    counts = df["cluster"].value_counts().sort_index().rename_axis("cluster").reset_index(name="Jumlah observasi")
    counts["Nama cluster"] = counts["cluster"].apply(lambda x: f"Cluster {int(x)}")
    fig = px.pie(
        counts, names="Nama cluster", values="Jumlah observasi",
        hole=.66, color="Nama cluster",
        color_discrete_sequence=PALETTE
    )
    fig.update_traces(
        textposition="outside", textinfo="percent+label",
        textfont=dict(color="#14283F", size=14),
        marker=dict(line=dict(color="white", width=3)),
        hovertemplate="<b>%{label}</b><br>%{value:,} observasi<br>%{percent}<extra></extra>"
    )
    total = int(counts["Jumlah observasi"].sum())
    fig.add_annotation(
        text=f"<b>{total:,}</b><br><span style='font-size:10px;color:#819089'>Observasi</span>",
        x=.5,y=.5,showarrow=False,font=dict(size=23,color="#14283F")
    )
    fig.update_layout(showlegend=False)
    return base_layout(fig, 380)

def make_cluster_bubble(df):
    plot_df = df.copy()
    if len(plot_df) < 2:
        plot_df["PC1"] = 0.0
        plot_df["PC2"] = 0.0
    else:
        X = plot_df[FEATURES].fillna(0).astype(float)
        X_scaled = StandardScaler().fit_transform(X)
        coords = PCA(n_components=2, random_state=42).fit_transform(X_scaled)
        plot_df["PC1"] = coords[:,0]
        plot_df["PC2"] = coords[:,1]
    plot_df["Nama cluster"] = plot_df["cluster"].apply(lambda x: f"Cluster {int(x)}")
    plot_df["Total tenaga medis"] = plot_df[FEATURES].sum(axis=1)
    plot_df["Tahun"] = plot_df["tahun"].astype(str)
    fig = px.scatter(
        plot_df, x="PC1", y="PC2", color="Nama cluster",
        size="Total tenaga medis", size_max=30,
        hover_name="nama_fasilitas",
        hover_data={
            "Tahun":True, "jenis_fasilitas":True,
            "Total tenaga medis":True, "PC1":False, "PC2":False
        },
        color_discrete_sequence=PALETTE,
        labels={"PC1":"Komponen utama 1","PC2":"Komponen utama 2"},
        opacity=.78
    )
    fig.update_traces(
        marker=dict(line=dict(width=.8,color="white")),
        hovertemplate="<b>%{hovertext}</b><br>Tahun: %{customdata[0]}<br>Jenis: %{customdata[1]}<br>Total tenaga medis: %{marker.size:,}<extra></extra>"
    )
    fig.update_layout(
        legend=dict(orientation="h",y=1.08,x=0),
        xaxis_title="Komponen utama 1", yaxis_title="Komponen utama 2"
    )
    return base_layout(fig, 570)

def make_yearly_staff_chart(df):
    yearly = df.groupby("tahun")[FEATURES].sum().reset_index()
    yearly["Total tenaga medis"] = yearly[FEATURES].sum(axis=1)
    yearly["Tahun"] = yearly["tahun"].astype(str)
    fig = px.line(
        yearly, x="Tahun", y="Total tenaga medis", markers=True,
        color_discrete_sequence=["#159A91"],
        labels={"Tahun":"Tahun pengamatan","Total tenaga medis":"Jumlah tenaga medis"}
    )
    fig.update_traces(
        line=dict(width=3.5), marker=dict(size=10, line=dict(width=2,color="white")),
        hovertemplate="<b>%{x}</b><br>%{y:,} tenaga medis<extra></extra>"
    )
    fig.update_layout(xaxis_title="", yaxis_title="Jumlah tenaga medis", showlegend=False)
    return base_layout(fig, 370)

def make_cluster_profile_chart(profile):
    if profile.empty:
        fig = go.Figure()
        fig.add_annotation(text="Tidak ada cluster pada filter yang dipilih.",showarrow=False)
        return base_layout(fig, 370)
    mean_cols = [c for c in profile.columns if c.endswith("_mean")]
    rows=[]
    for _, r in profile.iterrows():
        for c in mean_cols:
            key=c.replace("_mean","")
            rows.append({
                "Cluster":f"Cluster {int(r['cluster'])}",
                "Kategori":LABELS.get(key,key),
                "Rata-rata":float(r[c])
            })
    d=pd.DataFrame(rows)
    fig=px.bar(
        d,x="Kategori",y="Rata-rata",color="Cluster",barmode="group",
        color_discrete_sequence=PALETTE,
        labels={"Kategori":"","Rata-rata":"Rata-rata jumlah tenaga medis"}
    )
    fig.update_traces(
        marker_line_width=0,
        hovertemplate="<b>%{fullData.name}</b><br>%{x}<br>Rata-rata: %{y:.2f}<extra></extra>"
    )
    fig.update_layout(legend=dict(orientation="h",y=1.12,x=0),bargap=.22,bargroupgap=.08)
    return base_layout(fig, 390)

def make_elbow_chart(eval_df):
    d=eval_df.sort_values("K")
    fig=px.line(
        d,x="K",y="Inertia",markers=True,
        color_discrete_sequence=["#159A91"],
        labels={"K":"Jumlah cluster (K)","Inertia":"Inertia (WCSS)"}
    )
    fig.update_traces(
        line=dict(width=3.5),marker=dict(size=9,line=dict(width=2,color="white")),
        hovertemplate="K = %{x}<br>Inertia: %{y:,.2f}<extra></extra>"
    )
    fig.update_layout(xaxis=dict(dtick=1,title="Jumlah cluster (K)"),yaxis_title="Inertia (WCSS)",showlegend=False)
    return base_layout(fig, 380)

def make_silhouette_chart(eval_df):
    d=eval_df.sort_values("K")
    fig=px.line(
        d,x="K",y="Silhouette Score",markers=True,
        color_discrete_sequence=["#E3A64B"],
        labels={"K":"Jumlah cluster (K)","Silhouette Score":"Silhouette Score"}
    )
    fig.update_traces(
        line=dict(width=3.5),marker=dict(size=9,line=dict(width=2,color="white")),
        hovertemplate="K = %{x}<br>Silhouette Score: %{y:.4f}<extra></extra>"
    )
    fig.update_layout(
        xaxis=dict(dtick=1,title="Jumlah cluster (K)"),
        yaxis=dict(range=[-1,1],title="Silhouette Score"),
        showlegend=False
    )
    return base_layout(fig, 380)
