
import { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import DroneMap from "./components/DroneMap";

import {
  Activity,
  AlertTriangle,
  Bell,
  Brain,
  Car,
  CheckCircle,
  Clock,
  MapPin,
  RefreshCw,
  Search,
  Shield,
  Video,
  Wifi,
  Plane,
  Database,
  Gauge,
  Eye,
  X
} from "lucide-react";

import "./App.css";

const API_URL = "https://drone-security-analyst-agent-mo5r.onrender.com";

function App() {
  const [frames, setFrames] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [telemetry, setTelemetry] = useState([]);

  const [query, setQuery] = useState("");
  const [searchResults, setSearchResults] = useState([]);
  const [searchType, setSearchType] = useState("semantic");

  const [loading, setLoading] = useState(false);
  const [runningAgent, setRunningAgent] = useState(false);
  const [error, setError] = useState("");

  // AI summary states
  const [summary, setSummary] = useState("");
  const [summaryType, setSummaryType] = useState("");
  const [summaryLoading, setSummaryLoading] = useState(false);
  const [summaryError, setSummaryError] = useState("");

  // Selected simulated frame
  const [selectedFrame, setSelectedFrame] = useState(null);

  // Sidebar navigation
  const scrollToSection = (sectionId) => {
    if (sectionId === "dashboard") {
      window.scrollTo({
        top: 0,
        behavior: "smooth"
      });
      return;
    }

    document.getElementById(sectionId)?.scrollIntoView({
      behavior: "smooth",
      block: "start"
    });
  };

  // Fetch dashboard data
  const fetchDashboardData = async () => {
    setLoading(true);
    setError("");

    try {
      const [
        framesResponse,
        alertsResponse,
        telemetryResponse
      ] = await Promise.all([
        fetch(`${API_URL}/frames`),
        fetch(`${API_URL}/alerts`),
        fetch(`${API_URL}/telemetry`)
      ]);

      if (
        !framesResponse.ok ||
        !alertsResponse.ok ||
        !telemetryResponse.ok
      ) {
        throw new Error("Failed to fetch dashboard data.");
      }

      const framesData = await framesResponse.json();
      const alertsData = await alertsResponse.json();
      const telemetryData = await telemetryResponse.json();

      setFrames(framesData.frames || []);
      setAlerts(alertsData.alerts || []);
      setTelemetry(telemetryData.telemetry || []);

    } catch (err) {
      setError(
        "Cannot connect to backend. Make sure FastAPI is running on port 8000."
      );
    } finally {
      setLoading(false);
    }
  };

  // Fetch AI-generated security report
  const fetchSummary = async () => {
    setSummaryLoading(true);
    setSummaryError("");

    try {
      const response = await fetch(`${API_URL}/summary`);

      if (!response.ok) {
        throw new Error("Failed to generate AI security report.");
      }

      const data = await response.json();

      setSummary(data.summary || "");
      setSummaryType(data.summary_type || "");

      if (!data.summary) {
        setSummaryError(
          data.message || "No AI report available. Run the security agent first."
        );
      }

    } catch (err) {
      setSummaryError(
        "Unable to fetch AI report. Please check the backend."
      );
    } finally {
      setSummaryLoading(false);
    }
  };

  // Load dashboard on startup
  useEffect(() => {
    fetchDashboardData();
    fetchSummary();
  }, []);

  // Refresh dashboard
  const refreshDashboard = async () => {
    await Promise.all([
      fetchDashboardData(),
      fetchSummary()
    ]);
  };

  // Run security agent
  const runAgent = async () => {
    setRunningAgent(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}/run-agent`, {
        method: "POST"
      });

      if (!response.ok) {
        throw new Error("Agent execution failed.");
      }

      await response.json();

      setSelectedFrame(null);

      await Promise.all([
        fetchDashboardData(),
        fetchSummary()
      ]);

      setSearchResults([]);

    } catch (err) {
      setError(
        "Unable to run security agent. Check the backend terminal."
      );
    } finally {
      setRunningAgent(false);
    }
  };

  // Search video events
  const handleSearch = async (event) => {
    event.preventDefault();

    if (!query.trim()) return;

    setError("");

    try {
      let endpoint = "";

      if (searchType === "semantic") {
        endpoint = `${API_URL}/search?q=${encodeURIComponent(query)}`;
      } else if (searchType === "object") {
        endpoint = `${API_URL}/search/object?name=${encodeURIComponent(query)}`;
      } else {
        endpoint = `${API_URL}/search/time?timestamp=${encodeURIComponent(query)}`;
      }

      const response = await fetch(endpoint);

      if (!response.ok) {
        throw new Error("Search failed.");
      }

      const data = await response.json();

      setSearchResults(data.results || []);

    } catch (err) {
      setError(
        "Search failed. Please check your query and backend."
      );
    }
  };

  // Investigate a security alert
  const investigateAlert = (alert) => {
    const matchingFrame = frames.find(
      (frame) => Number(frame.frame_id) === Number(alert.frame_id)
    );

    if (!matchingFrame) {
      setError(
        `Could not find video frame #${alert.frame_id} associated with this alert.`
      );
      return;
    }

    setError("");
    setSelectedFrame(matchingFrame);

    requestAnimationFrame(() => {
      document.getElementById("video-frames")?.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });
    });
  };

  // Select a frame when its map marker is clicked
  const handleMapFrameSelect = (frameId) => {
    const matchingFrame = frames.find(
      (frame) => Number(frame.frame_id) === Number(frameId)
    );

    if (!matchingFrame) {
      setError(`Could not find video frame #${frameId}.`);
      return;
    }

    setError("");
    setSelectedFrame(matchingFrame);

    requestAnimationFrame(() => {
      document.getElementById("video-frames")?.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });
    });
  };

  // Find telemetry associated with selected simulated frame
  const selectedTelemetry = selectedFrame
    ? telemetry.find(
        (record) =>
          Number(record.frame_id) === Number(selectedFrame.frame_id)
      )
    : null;

  // Dashboard metrics
  const vehicleEntries = frames.filter(
    (frame) =>
      frame.objects?.includes("blue Ford F150") &&
      frame.activities?.includes("entry")
  ).length;

  const highAlerts = alerts.filter(
    (alert) => alert.severity === "HIGH"
  ).length;

  const latestTelemetry = telemetry[telemetry.length - 1];

  return (
    <div className="app">

      {/* Sidebar */}
      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon">
            <Shield size={25} />
          </div>

          <div>
            <h2>SkyWatch</h2>
            <span>DRONE SECURITY AI</span>
          </div>
        </div>

        <div className="nav-section">

          <p className="nav-heading">MONITORING</p>

          <button
            type="button"
            className="nav-item active"
            onClick={() => scrollToSection("dashboard")}
          >
            <Activity size={19} />
            Dashboard
          </button>

          <button
            type="button"
            className="nav-item"
            onClick={() => scrollToSection("video-frames")}
          >
            <Video size={19} />
            Video Frames
          </button>

          <button
            type="button"
            className="nav-item"
            onClick={() => scrollToSection("security-alerts")}
          >
            <Bell size={19} />
            Security Alerts
          </button>

          <button
            type="button"
            className="nav-item"
            onClick={() => scrollToSection("drone-telemetry")}
          >
            <Plane size={19} />
            Drone Telemetry
          </button>

        </div>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span className="status-dot"></span>

            <div>
              <strong>System Online</strong>
              <small>Monitoring active</small>
            </div>
          </div>
        </div>

      </aside>

      {/* Main Dashboard */}
      <main className="main-content" id="dashboard">

        <header className="topbar">

          <div>
            <h1>Security Dashboard</h1>
            <p>Real-time drone monitoring and intelligence</p>
          </div>

          <div className="topbar-actions">

            <div className="connection-status">
              <Wifi size={16} />
              Backend Connected
            </div>

            <button
              className="refresh-button"
              onClick={refreshDashboard}
              disabled={loading || summaryLoading}
            >
              <RefreshCw size={16} />
              Refresh
            </button>

            <button
              className="run-button"
              onClick={runAgent}
              disabled={runningAgent}
            >
              <Activity size={17} />
              {runningAgent ? "Running..." : "Run Security Agent"}
            </button>

          </div>

        </header>

        {error && (
          <div className="error-message">
            <AlertTriangle size={18} />
            {error}
          </div>
        )}

        {/* Metrics */}
        <section className="metrics-grid">

          <div className="metric-card">
            <div className="metric-top">
              <span>Video Frames</span>
              <Video size={21} />
            </div>
            <h2>{frames.length}</h2>
            <p>Frames analyzed</p>
          </div>

          <div className="metric-card">
            <div className="metric-top">
              <span>Security Alerts</span>
              <AlertTriangle size={21} />
            </div>
            <h2>{alerts.length}</h2>
            <p>{highAlerts} high severity</p>
          </div>

          <div className="metric-card">
            <div className="metric-top">
              <span>Vehicle Entries</span>
              <Car size={21} />
            </div>
            <h2>{vehicleEntries}</h2>
            <p>Blue Ford F150</p>
          </div>

          <div className="metric-card">
            <div className="metric-top">
              <span>Telemetry Records</span>
              <Gauge size={21} />
            </div>
            <h2>{telemetry.length}</h2>
            <p>Drone observations</p>
          </div>

        </section>

        {/* AI Security Intelligence */}
        <section className="section-card ai-section">

          <div className="section-heading">

            <div>
              <h2>
                <Brain size={22} />
                AI Security Intelligence
              </h2>
              <p>
                AI-generated incident analysis and recommendations
              </p>
            </div>

            <div className="ai-heading-actions">

              {summaryType && (
                <span className="ai-provider">
                  {summaryType === "gemini" ? "GEMINI AI" : "FALLBACK REPORT"}
                </span>
              )}

              <button
                className="refresh-button"
                onClick={fetchSummary}
                disabled={summaryLoading}
              >
                <RefreshCw size={15} />
                {summaryLoading ? "Generating..." : "Refresh AI Report"}
              </button>

            </div>

          </div>

          {summaryLoading ? (
            <div className="ai-loading">
              <Brain size={22} />
              <p>Generating AI security analysis...</p>
            </div>
          ) : summaryError ? (
            <div className="ai-error">
              <AlertTriangle size={18} />
              <p>{summaryError}</p>
            </div>
          ) : summary ? (
            <div className="markdown-report">
              <ReactMarkdown>{summary}</ReactMarkdown>
            </div>
          ) : (
            <p>No AI report available. Run the security agent first.</p>
          )}

        </section>

        {/* Drone Telemetry */}
        <section
          className="section-card"
          id="drone-telemetry"
        >

          <div className="section-heading">

            <div>
              <h2>Drone Telemetry</h2>
              <p>Latest recorded drone information</p>
            </div>

            <span className="live-label">
              <span className="status-dot"></span>
              SIMULATED DATA
            </span>

          </div>

          {latestTelemetry ? (
            <div className="telemetry-grid">

              <div className="telemetry-item">
                <MapPin size={19} />
                <div>
                  <span>Latitude</span>
                  <strong>{latestTelemetry.latitude}</strong>
                </div>
              </div>

              <div className="telemetry-item">
                <MapPin size={19} />
                <div>
                  <span>Longitude</span>
                  <strong>{latestTelemetry.longitude}</strong>
                </div>
              </div>

              <div className="telemetry-item">
                <Plane size={19} />
                <div>
                  <span>Altitude</span>
                  <strong>{latestTelemetry.altitude} m</strong>
                </div>
              </div>

              <div className="telemetry-item">
                <Gauge size={19} />
                <div>
                  <span>Speed</span>
                  <strong>{latestTelemetry.speed} m/s</strong>
                </div>
              </div>

            </div>
          ) : (
            <p>No telemetry records available.</p>
          )}

          {/* Interactive Drone Location Map */}
          <DroneMap
            telemetry={telemetry}
            selectedFrameId={selectedFrame?.frame_id ?? null}
            onSelectFrame={handleMapFrameSelect}
          />

          {/* Telemetry History */}
          <div className="telemetry-history">

            <div className="section-heading">
              <div>
                <h3>Telemetry History</h3>
                <p>Complete record of drone observations</p>
              </div>

              <Database size={20} />
            </div>

            {telemetry.length > 0 ? (
              <div className="table-wrapper">

                <table>
                  <thead>
                    <tr>
                      <th>Frame</th>
                      <th>Timestamp</th>
                      <th>Latitude</th>
                      <th>Longitude</th>
                      <th>Altitude</th>
                      <th>Speed</th>
                    </tr>
                  </thead>

                  <tbody>
                    {telemetry.map((record) => (
                      <tr key={record.frame_id}>
                        <td>#{record.frame_id}</td>
                        <td>{record.timestamp}</td>
                        <td>{record.latitude}</td>
                        <td>{record.longitude}</td>
                        <td>{record.altitude} m</td>
                        <td>{record.speed} m/s</td>
                      </tr>
                    ))}
                  </tbody>
                </table>

              </div>
            ) : (
              <p>No telemetry history available.</p>
            )}

          </div>

        </section>

        {/* Search Video Intelligence */}
        <section className="section-card">

          <div className="section-heading">

            <div>
              <h2>Search Video Intelligence</h2>
              <p>Retrieve previously recorded drone observations</p>
            </div>

            <Search size={21} />

          </div>

          <form className="search-form" onSubmit={handleSearch}>

            <select
              value={searchType}
              onChange={(e) => setSearchType(e.target.value)}
            >
              <option value="semantic">Semantic Search</option>
              <option value="object">Object Search</option>
              <option value="time">Time Search</option>
            </select>

            <input
              type="text"
              placeholder={
                searchType === "semantic"
                  ? "Ask a question about drone activity..."
                  : searchType === "object"
                  ? "Enter object name..."
                  : "Enter date or timestamp..."
              }
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />

            <button type="submit">
              <Search size={17} />
              Search
            </button>

          </form>

          {searchResults.length > 0 && (
            <div className="search-results">

              <h3>Search Results ({searchResults.length})</h3>

              {searchResults.map((frame, index) => {

                const objects =
                  frame.objects ||
                  frame.metadata?.objects?.split(", ").filter(Boolean) ||
                  [];

                const activities =
                  frame.activities ||
                  frame.metadata?.activities?.split(", ").filter(Boolean) ||
                  [];

                return (
                  <div
                    className="result-item"
                    key={`${frame.frame_id}-${index}`}
                  >

                    <div className="result-number">
                      {frame.frame_id}
                    </div>

                    <div>
                      <strong>{frame.description}</strong>

                      <p>
                        {frame.metadata?.timestamp || frame.timestamp}
                      </p>

                      <div className="tags">
                        {objects.map((object) => (
                          <span key={object}>{object}</span>
                        ))}

                        {activities.map((activity) => (
                          <span key={activity}>{activity}</span>
                        ))}
                      </div>
                    </div>

                  </div>
                );
              })}

            </div>
          )}

          {searchResults.length === 0 && (
            <p className="empty-search">
              Search results will appear here.
            </p>
          )}

        </section>

        {/* Security Alerts */}
        <section
          className="section-card"
          id="security-alerts"
        >

          <div className="section-heading">

            <div>
              <h2>Recent Security Alerts</h2>
              <p>Events detected by security monitoring rules</p>
            </div>

            <AlertTriangle size={21} />

          </div>

          {alerts.length === 0 ? (
            <p>No security alerts available.</p>
          ) : (
            <div className="alerts-list">

              {alerts.map((alert) => (
                <div className="alert-item" key={alert.alert_id}>

                  <div
                    className={`alert-icon ${alert.severity.toLowerCase()}`}
                  >
                    {alert.severity === "HIGH" ? (
                      <AlertTriangle size={20} />
                    ) : (
                      <CheckCircle size={20} />
                    )}
                  </div>

                  <div className="alert-details">
                    <strong>{alert.message}</strong>

                    <span>
                      <Clock size={14} />
                      {alert.timestamp}
                    </span>

                    <small>Frame ID: {alert.frame_id}</small>

                    <button
                      type="button"
                      className="investigate-button"
                      onClick={() => investigateAlert(alert)}
                    >
                      <Eye size={15} />
                      Investigate Alert
                    </button>
                  </div>

                  <span
                    className={`severity ${alert.severity.toLowerCase()}`}
                  >
                    {alert.severity}
                  </span>

                </div>
              ))}

            </div>
          )}

        </section>

        {/* Video Frame Records */}
        <section
          className="section-card"
          id="video-frames"
        >

          <div className="section-heading">

            <div>
              <h2>Video Frame Records</h2>
              <p>Frame-by-frame activity log — select a frame to inspect it</p>
            </div>

            <Database size={21} />

          </div>

          <div className="table-wrapper">

            <table>
              <thead>
                <tr>
                  <th>Frame</th>
                  <th>Timestamp</th>
                  <th>Description</th>
                  <th>Objects</th>
                  <th>Activities</th>
                  <th>Details</th>
                </tr>
              </thead>

              <tbody>
                {frames.map((frame) => (
                  <tr key={frame.frame_id}>
                    <td>#{frame.frame_id}</td>
                    <td>{frame.timestamp}</td>
                    <td>{frame.description}</td>
                    <td>
                      {(frame.objects || []).join(", ") || "None"}
                    </td>
                    <td>
                      {(frame.activities || []).join(", ") || "None"}
                    </td>
                    <td>
                      <button
                        type="button"
                        className="view-details-button"
                        onClick={() => setSelectedFrame(frame)}
                      >
                        <Eye size={15} />
                        View Details
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

          </div>

          {/* Selected Frame Details */}
          {selectedFrame && (
            <div className="frame-details-panel">

              <div className="section-heading">

                <div>
                  <h3>
                    <Video size={20} />
                    Frame #{selectedFrame.frame_id} Details
                  </h3>
                  <p>Detailed observation and associated drone telemetry</p>
                </div>

                <button
                  type="button"
                  className="close-details-button"
                  onClick={() => setSelectedFrame(null)}
                  aria-label="Close frame details"
                >
                  <X size={20} />
                </button>

              </div>

              <div className="frame-detail-content">

                <div className="frame-detail-item">
                  <span>Frame ID</span>
                  <strong>#{selectedFrame.frame_id}</strong>
                </div>

                <div className="frame-detail-item">
                  <span>Timestamp</span>
                  <strong>{selectedFrame.timestamp}</strong>
                </div>

                <div className="frame-detail-item full-width">
                  <span>Frame Description</span>
                  <strong>{selectedFrame.description}</strong>
                </div>

                <div className="frame-detail-item full-width">
                  <span>Detected Objects</span>

                  <div className="tags">
                    {(selectedFrame.objects || []).length > 0
                      ? selectedFrame.objects.map((object) => (
                          <span key={object}>{object}</span>
                        ))
                      : "No objects detected"}
                  </div>
                </div>

                <div className="frame-detail-item full-width">
                  <span>Detected Activities</span>

                  <div className="tags">
                    {(selectedFrame.activities || []).length > 0
                      ? selectedFrame.activities.map((activity) => (
                          <span key={activity}>{activity}</span>
                        ))
                      : "No activities detected"}
                  </div>
                </div>

              </div>

              {/* Associated Telemetry */}
              <div className="frame-telemetry">

                <h4>
                  <Gauge size={18} />
                  Associated Drone Telemetry
                </h4>

                {selectedTelemetry ? (
                  <div className="frame-detail-content">

                    <div className="frame-detail-item">
                      <span>Drone ID</span>
                      <strong>{selectedTelemetry.drone_id}</strong>
                    </div>

                    <div className="frame-detail-item">
                      <span>Altitude</span>
                      <strong>{selectedTelemetry.altitude} m</strong>
                    </div>

                    <div className="frame-detail-item">
                      <span>Speed</span>
                      <strong>{selectedTelemetry.speed} m/s</strong>
                    </div>

                    <div className="frame-detail-item">
                      <span>Latitude</span>
                      <strong>{selectedTelemetry.latitude}</strong>
                    </div>

                    <div className="frame-detail-item">
                      <span>Longitude</span>
                      <strong>{selectedTelemetry.longitude}</strong>
                    </div>

                  </div>
                ) : (
                  <p>No telemetry record found for this frame.</p>
                )}

              </div>

            </div>
          )}

        </section>

        <footer>
          Drone Security Analyst Agent · AI-powered monitoring prototype
        </footer>

      </main>

    </div>
  );
}

export default App;
