import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
import base64
from pathlib import Path
from PIL import Image


def orbit_positions(df, seed=7):
    rng = np.random.default_rng(seed)
    n = len(df)

    radius = 1 + df["PERIGEE"].to_numpy() / 6378
    inc = np.radians(df["INCLINATION"].to_numpy())

    u = rng.uniform(0, 2 * np.pi, n)
    raan = rng.uniform(0, 2 * np.pi, n)

    x0 = np.cos(u)
    y0 = np.sin(u) * np.sin(inc)
    z0 = np.sin(u) * np.cos(inc)

    x = (x0 * np.cos(raan) + z0 * np.sin(raan)) * radius
    z = (-x0 * np.sin(raan) + z0 * np.cos(raan)) * radius
    y = y0 * radius

    return x, y, z


def earth_surface(path="assets/earth.jpg"):
    try:
        img = Image.open(path).convert("RGB").resize((360, 180))
    except FileNotFoundError:
        return plain_earth()

    pal = img.quantize(colors=64)
    idx = np.array(pal)

    p = (pal.getpalette() + [0] * 192)[:192]

    colorscale = [
        [i / 63, f"rgb({p[3*i]},{p[3*i+1]},{p[3*i+2]})"]
        for i in range(64)
    ]

    lon, lat = np.meshgrid(
        np.linspace(-np.pi, np.pi, idx.shape[1]),
        np.linspace(np.pi / 2, -np.pi / 2, idx.shape[0])
    )

    return go.Surface(
        x=np.cos(lat) * np.cos(lon),
        y=np.sin(lat),
        z=-np.cos(lat) * np.sin(lon),
        surfacecolor=idx,
        colorscale=colorscale,
        cmin=0,
        cmax=63,
        showscale=False,
        hoverinfo="skip",
        lighting=dict(ambient=0.9, diffuse=0.3),
    )


def plain_earth():
    u, v = np.mgrid[0:2 * np.pi:60j, 0:np.pi:30j]

    return go.Surface(
        x=np.cos(u) * np.sin(v),
        y=np.cos(v),
        z=np.sin(u) * np.sin(v),
        colorscale=[[0, "#0b2f6b"], [1, "#1c60b0"]],
        showscale=False,
        hoverinfo="skip",
    )


def make_globe(df):
    x, y, z = orbit_positions(df)

    names = df["OBJECT_NAME"].to_numpy()
    is_zone = (df["CLUSTER"] != "Noise").to_numpy()
    codes = df["CLUSTER"].astype("category").cat.codes.to_numpy()

    other = go.Scatter3d(
        x=x[~is_zone],
        y=y[~is_zone],
        z=z[~is_zone],
        mode="markers",
        marker=dict(size=1.0, color="#9AA4C8", opacity=0.25),
        text=names[~is_zone],
        hoverinfo="text",
    )

    zones = go.Scatter3d(
        x=x[is_zone],
        y=y[is_zone],
        z=z[is_zone],
        mode="markers",
        marker=dict(size=1.2, color=codes[is_zone], colorscale="Turbo", opacity=0.65),
        text=names[is_zone],
        hoverinfo="text",
    )

    fig = go.Figure([earth_surface(), other, zones])

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        scene=dict(
            xaxis_visible=False,
            yaxis_visible=False,
            zaxis_visible=False,
            aspectmode="data",
            bgcolor="rgba(0,0,0,0)",
            camera=dict(eye=dict(x=1.8, y=0.5, z=0.0)),
        ),
        margin=dict(l=0, r=0, t=0, b=0),
        height=620,
        showlegend=False,
    )

    return fig


def _sat_img(path, css):
    p = Path(path)
    if not p.exists():
        return ""  # no image file: the globe still works without satellites
    data = base64.b64encode(p.read_bytes()).decode()
    return f'<img class="sat" src="data:image/png;base64,{data}" style="{css}">'


def make_globe_html(fig):
    globe_html = pio.to_html(
        fig,
        full_html=False,
        include_plotlyjs="cdn",
        config={"responsive": True, "displayModeBar": False},
        div_id="orbitguard-globe",
    )

    sats = (
        _sat_img("assets/satellite_left.png", "left:4%; top:12%; width:92px;")
        + _sat_img("assets/satellite_right.png", "right:3%; top:7%; width:124px; animation-delay:-3s;")
    )

    style = """
    <style>
        body { margin: 0; background: transparent; overflow: hidden; }
        .sat {
            position: absolute;
            pointer-events: none;
            z-index: 5;
            filter: drop-shadow(0 0 10px rgba(84, 217, 233, 0.35));
            animation: float 6s ease-in-out infinite;
        }
        @keyframes float {
            0%, 100% { transform: translateY(0) rotate(0deg); }
            50% { transform: translateY(-10px) rotate(2deg); }
        }
    </style>
    """

    script = """
    <script>
        const globe = document.getElementById("orbitguard-globe");
        let angle = 0;
        let timer = null;

        function rotateGlobe() {
            angle += 0.006;
            Plotly.relayout(globe, {
                "scene.camera.eye": {x: 1.8 * Math.cos(angle), y: 0.5, z: 1.8 * Math.sin(angle)}
            });
        }
        function start() { if (timer === null) { timer = setInterval(rotateGlobe, 50); } }
        function stop() { clearInterval(timer); timer = null; }

        globe.addEventListener("mouseenter", stop);
        globe.addEventListener("mouseleave", function () {
            const eye = globe.layout.scene.camera.eye;
            angle = Math.atan2(eye.z, eye.x);
            start();
        });

        function waitForGlobe() {
            if (globe && globe._fullLayout) { start(); } else { setTimeout(waitForGlobe, 100); }
        }
        waitForGlobe();
    </script>
    """
    return style + '<div style="position:relative;">' + globe_html + sats + "</div>" + script
