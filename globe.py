import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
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
        marker=dict(size=0.8, color="#9AA4C8", opacity=0.25),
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
        height=480,
        showlegend=False,
    )

    return fig


def make_globe_html(fig):
    # Convert the existing Plotly figure into HTML.
    globe_html = pio.to_html(
        fig,
        full_html=False,
        include_plotlyjs="cdn",
        config={"responsive": True},
        div_id="orbitguard-globe",
    )

    # Add JavaScript controls and rotation.
    controls = """
    <div style="text-align:center; margin-top:8px;">
        <button id="rotateButton"
            style="background:#1769AA; color:white; border:0;
            padding:9px 22px; border-radius:7px; cursor:pointer;">
            Pause Rotation
        </button>

      
    </div>

    <script>
        const globe = document.getElementById("orbitguard-globe");
        const rotateButton = document.getElementById("rotateButton");

        let angle = 0;
        let rotationTimer = null;
        let rotating = true;

        function rotateGlobe() {
           angle += 0.006;

            Plotly.relayout(globe, {
                "scene.camera.eye": {
                    x: 1.8 * Math.cos(angle),
                    y: 0.5,
                    z: 1.8 * Math.sin(angle)
                }
            });
        }

        function startRotation() {
            if (rotationTimer !== null) {
                return;
            }

            rotating = true;
            rotateButton.textContent = "Pause Rotation";

            rotationTimer = setInterval(rotateGlobe, 50);
        }

        function stopRotation() {
            clearInterval(rotationTimer);
            rotationTimer = null;
            rotating = false;
            rotateButton.textContent = "Resume Rotation";
        }

        rotateButton.addEventListener("click", function() {
            if (rotating) {
                stopRotation();
            } else {
                startRotation();
            }
        });

        function waitForGlobe() {
            if (globe && globe._fullLayout) {
                startRotation();
            } else {
                setTimeout(waitForGlobe, 100);
            }
        }

        waitForGlobe();
    </script>
    """

    return globe_html + controls