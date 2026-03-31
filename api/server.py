from flask import Flask, jsonify
from src.core.state import SystemState
from src.sensors.gps import GPSSensor
from src.core.logger import CSVLogger
from src.core.navigation import NavigationEngine
from src.sensors.temperature import TemperatureSensor

app = Flask(__name__)

state = SystemState()
gps = GPSSensor(state)
logger = CSVLogger(state)
nav = NavigationEngine(state)
temp = TemperatureSensor(state)

gps.start()
logger.start()
temp.start()


@app.route("/status")
def status():
    nav.update()
    snapshot = state.snapshot()
    snapshot.pop("_lock", None)
    return jsonify(snapshot)


@app.route("/reset", methods=["POST"])
def reset():
    nav.reset_trip()
    return jsonify({"status": "reset"})


@app.route("/")
def index():
    return """
    <html>
    <head>
        <title>Fish-Smart Dashboard</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">

        <link rel="stylesheet"
              href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
        <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

        <style>
            :root {
                --bg: #05070a;
                --panel: #11161c;
                --panel2: #17212b;
                --text: #eaf6ff;
                --muted: #9db4c7;
                --accent: #35c2ff;
                --accent2: #00e5a8;
                --danger: #ff4d4d;
                --border: rgba(255,255,255,0.08);
            }

            * { box-sizing: border-box; }

            body {
                margin: 0;
                padding: 0;
                background: var(--bg);
                color: var(--text);
                font-family: Arial, Helvetica, sans-serif;
                overflow: hidden;
            }

            #app {
                height: 100vh;
                width: 100vw;
                display: flex;
                flex-direction: column;
            }

            #header {
                height: 56px;
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 0 14px;
                background: rgba(0,0,0,0.45);
                border-bottom: 1px solid var(--border);
                z-index: 1001;
            }

            #title {
                font-size: 18px;
                font-weight: 700;
                letter-spacing: 0.4px;
            }

            #gpsStatus {
                font-size: 13px;
                color: var(--muted);
            }

            #content {
                position: relative;
                flex: 1;
                overflow: hidden;
            }

            .tabPage {
                position: absolute;
                inset: 0;
                display: none;
            }

            .tabPage.active {
                display: block;
            }

            #mapTab {
                background: black;
            }

            #map {
                height: 100%;
                width: 100%;
            }

            #mapOverlay {
                position: absolute;
                top: 12px;
                left: 12px;
                right: 12px;
                display: flex;
                justify-content: space-between;
                gap: 12px;
                z-index: 1000;
                pointer-events: none;
            }

            .overlayPanel {
                background: rgba(0, 0, 0, 0.68);
                border: 1px solid var(--border);
                border-radius: 14px;
                padding: 10px 12px;
                min-width: 150px;
                backdrop-filter: blur(4px);
                pointer-events: auto;
            }

            .overlayLabel {
                font-size: 11px;
                color: var(--muted);
                text-transform: uppercase;
                letter-spacing: 0.08em;
                margin-bottom: 4px;
            }

            .overlayValue {
                font-size: 20px;
                font-weight: 700;
            }

            #sensorsTab {
                overflow-y: auto;
                padding: 14px 14px 80px 14px;
                background:
                    linear-gradient(180deg, #0b1016 0%, #0a0f14 100%);
            }

            .grid {
                display: grid;
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 12px;
            }

            .card {
                background: linear-gradient(180deg, var(--panel2), var(--panel));
                border: 1px solid var(--border);
                border-radius: 16px;
                padding: 14px;
                box-shadow: 0 8px 24px rgba(0,0,0,0.22);
            }

            .cardTitle {
                font-size: 12px;
                color: var(--muted);
                text-transform: uppercase;
                letter-spacing: 0.08em;
                margin-bottom: 8px;
            }

            .cardValue {
                font-size: 26px;
                font-weight: 700;
                line-height: 1.1;
            }

            .cardSub {
                margin-top: 6px;
                font-size: 13px;
                color: var(--muted);
            }

            .wide {
                grid-column: 1 / -1;
            }

            .buttonRow {
                display: flex;
                gap: 10px;
                margin-top: 14px;
            }

            button {
                appearance: none;
                border: none;
                border-radius: 12px;
                padding: 12px 14px;
                font-size: 15px;
                font-weight: 700;
                cursor: pointer;
            }

            #resetBtn {
                background: var(--danger);
                color: white;
                width: 100%;
            }

            #tabBar {
                height: 64px;
                display: grid;
                grid-template-columns: 1fr 1fr;
                border-top: 1px solid var(--border);
                background: rgba(8, 12, 18, 0.96);
                z-index: 1001;
            }

            .tabBtn {
                border: none;
                background: transparent;
                color: var(--muted);
                font-size: 14px;
                font-weight: 700;
                cursor: pointer;
            }

            .tabBtn.active {
                color: var(--accent);
                background: rgba(53,194,255,0.08);
            }

            .miniStatRow {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 10px;
                margin-top: 12px;
            }

            .miniStat {
                background: rgba(255,255,255,0.03);
                border-radius: 12px;
                padding: 10px;
                border: 1px solid rgba(255,255,255,0.05);
            }

            .miniLabel {
                color: var(--muted);
                font-size: 11px;
                margin-bottom: 4px;
                text-transform: uppercase;
            }

            .miniValue {
                font-size: 18px;
                font-weight: 700;
            }
        </style>
    </head>
    <body>
        <div id="app">
            <div id="header">
                <div id="title">Fish-Smart</div>
                <div id="gpsStatus">Searching for GPS...</div>
            </div>

            <div id="content">
                <div id="mapTab" class="tabPage active">
                    <div id="map"></div>

                    <div id="mapOverlay">
                        <div class="overlayPanel">
                            <div class="overlayLabel">Heading / Drift</div>
                            <div class="overlayValue" id="mapBearing">--°</div>
                        </div>

                        <div class="overlayPanel" style="text-align:right;">
                            <div class="overlayLabel">Speed</div>
                            <div class="overlayValue" id="mapSpeed">-- kn</div>
                        </div>
                    </div>
                </div>

                <div id="sensorsTab" class="tabPage">
                    <div class="grid">
                        <div class="card">
                            <div class="cardTitle">Water Temperature</div>
                            <div class="cardValue" id="tempC">-- °C</div>
                            <div class="cardSub" id="tempF">-- °F</div>
                        </div>

                        <div class="card">
                            <div class="cardTitle">Trip Distance</div>
                            <div class="cardValue" id="tripKm">0.000 km</div>
                            <div class="cardSub" id="tripM">0 m</div>
                        </div>

                        <div class="card">
                            <div class="cardTitle">GPS Speed</div>
                            <div class="cardValue" id="gpsSpeed">-- kn</div>
                            <div class="cardSub">Speed over ground</div>
                        </div>

                        <div class="card">
                            <div class="cardTitle">Drift Speed</div>
                            <div class="cardValue" id="driftSpeed">-- kn</div>
                            <div class="cardSub">Smoothed movement</div>
                        </div>

                        <div class="card wide">
                            <div class="cardTitle">Navigation</div>
                            <div class="miniStatRow">
                                <div class="miniStat">
                                    <div class="miniLabel">Bearing</div>
                                    <div class="miniValue" id="bearingVal">--°</div>
                                </div>
                                <div class="miniStat">
                                    <div class="miniLabel">Satellites</div>
                                    <div class="miniValue" id="satVal">0</div>
                                </div>
                                <div class="miniStat">
                                    <div class="miniLabel">Latitude</div>
                                    <div class="miniValue" id="latVal">--</div>
                                </div>
                                <div class="miniStat">
                                    <div class="miniLabel">Longitude</div>
                                    <div class="miniValue" id="lonVal">--</div>
                                </div>
                            </div>
                        </div>

                        <div class="card wide">
                            <div class="cardTitle">Trip Controls</div>
                            <div class="cardSub">
                                Reset clears the on-screen trip distance and track.
                            </div>
                            <div class="buttonRow">
                                <button id="resetBtn">Reset Trip</button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div id="tabBar">
                <button class="tabBtn active" data-tab="mapTab">Map</button>
                <button class="tabBtn" data-tab="sensorsTab">Sensors</button>
            </div>
        </div>

        <script>
            const map = L.map('map', { zoomControl: false });
            let mapInitialized = false;
            let followBoat = true;

            map.scrollWheelZoom.disable();

            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                maxZoom: 19
            }).addTo(map);

            const arrowIcon = L.divIcon({
                className: '',
                html: `
                    <div id="boatArrow" style="transform-origin:center;">
                        <svg width="40" height="40" viewBox="0 0 32 32">
                            <polygon points="16,2 28,30 16,24 4,30"
                                fill="#ff3b3b"
                                stroke="black"
                                stroke-width="1.2"/>
                        </svg>
                    </div>
                `,
                iconSize: [40, 40],
                iconAnchor: [20, 20]
            });

            const marker = L.marker([0,0], { icon: arrowIcon }).addTo(map);
            const track = L.polyline([], { color: '#00ff88', weight: 3 }).addTo(map);

            map.on("dragstart", () => {
                followBoat = false;
            });

            function safe(val, digits=2) {
                if (val === null || val === undefined || Number.isNaN(Number(val))) return "--";
                return Number(val).toFixed(digits);
            }

            function setTab(tabId) {
                document.querySelectorAll(".tabPage").forEach(el => el.classList.remove("active"));
                document.querySelectorAll(".tabBtn").forEach(el => el.classList.remove("active"));
                document.getElementById(tabId).classList.add("active");
                document.querySelector(`.tabBtn[data-tab="${tabId}"]`).classList.add("active");

                setTimeout(() => {
                    map.invalidateSize();
                }, 50);
            }

            document.querySelectorAll(".tabBtn").forEach(btn => {
                btn.addEventListener("click", () => setTab(btn.dataset.tab));
            });

            async function update() {
                try {
                    const res = await fetch('/status');
                    const data = await res.json();

                    const hasGPS = data.latitude !== null && data.longitude !== null;

                    document.getElementById("gpsStatus").innerText =
                        data.gps_fix ? `GPS Fix • ${data.num_sats ?? 0} sats` : "No GPS Fix";

                    if (hasGPS) {
                        const latlng = [data.latitude, data.longitude];

                        marker.setLatLng(latlng);
                        track.addLatLng(latlng);

                        if (!mapInitialized) {
                            map.setView(latlng, 17);
                            mapInitialized = true;
                        } else if (followBoat) {
                            map.panTo(latlng, { animate: true });
                        }

                        document.getElementById("latVal").innerText = Number(data.latitude).toFixed(6);
                        document.getElementById("lonVal").innerText = Number(data.longitude).toFixed(6);
                    }

                    const bearing = (data.drift_bearing !== null && data.drift_bearing !== undefined)
                        ? Number(data.drift_bearing).toFixed(1) + "°"
                        : "--°";

                    document.getElementById("bearingVal").innerText = bearing;
                    document.getElementById("mapBearing").innerText = bearing;

                    if (data.drift_bearing !== null && data.drift_bearing !== undefined) {
                        const arrow = document.getElementById("boatArrow");
                        arrow.style.transform = "rotate(" + data.drift_bearing + "deg)";
                    }

                    document.getElementById("mapSpeed").innerText =
                        safe(data.speed_knots, 2) + " kn";

                    document.getElementById("gpsSpeed").innerText =
                        safe(data.speed_knots, 2) + " kn";

                    document.getElementById("driftSpeed").innerText =
                        safe(data.drift_speed_knots, 2) + " kn";

                    document.getElementById("tripKm").innerText =
                        safe((data.trip_distance_m || 0) / 1000, 3) + " km";

                    document.getElementById("tripM").innerText =
                        safe((data.trip_distance_m || 0), 0) + " m";

                    document.getElementById("satVal").innerText =
                        (data.num_sats ?? 0);

                    document.getElementById("tempC").innerText =
                        safe(data.water_temp_c, 1) + " °C";

                    document.getElementById("tempF").innerText =
                        safe(data.water_temp_f, 1) + " °F";

                } catch (err) {
                    console.log(err);
                    document.getElementById("gpsStatus").innerText = "Connection issue";
                }
            }

            document.getElementById("resetBtn").addEventListener("click", async () => {
                await fetch('/reset', { method: 'POST' });
                track.setLatLngs([]);
                followBoat = true;
            });

            setInterval(update, 1000);
            update();
        </script>
    </body>
    </html>
    """


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)