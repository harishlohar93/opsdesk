import { useState, useEffect } from "react";
import { connectWebSocket } from "../services/websocket";
import {
  getTickets,
  getStats,
  createTicket,
} from "../services/api";

function Dashboard({ accessToken, onLogout }) {
  const [tickets, setTickets] = useState([]);
  const [stats, setStats] = useState({});
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [priority, setPriority] = useState("MEDIUM");
  const [notifications, setNotifications] = useState([]);

  const [socketConnected, setSocketConnected] = useState(false);

  async function loadDashboard() {
    setError("");
    setLoading(true);

    try {
      const [ticketData, statsData] = await Promise.all([
        getTickets(accessToken),
        getStats(accessToken),
      ]);

      setTickets(ticketData.results ?? ticketData);
      setStats(statsData);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, [accessToken]);

  useEffect(() => {

    if (!accessToken) return;

    const socket = connectWebSocket(
        accessToken,

        (notification) => {

            setNotifications((previous) => [
                notification,
                ...previous
            ].slice(0, 10));

            loadDashboard();

        },

        setSocketConnected
    );

    return () => {
        socket.onopen = null;
        socket.onmessage = null;
        socket.onclose = null;
        socket.onerror = null;
        socket.close();
        setSocketConnected(false);
    };

}, [accessToken]);

  async function handleCreateTicket(event) {
    event.preventDefault();
    setError("");
    setSubmitting(true);

    try {
      await createTicket(accessToken, {
        title,
        description,
        priority,
      });

      setTitle("");
      setDescription("");
      setPriority("MEDIUM");

      await loadDashboard();
    } catch (err) {
      setError(
        err.data
          ? JSON.stringify(err.data)
          : err.message
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="dashboard">
      <header>
        <h1>OpsDesk Dashboard</h1>

        <button onClick={onLogout}>
          Logout
        </button>
      </header>

      {error && <p className="error">{error}</p>}

      <div className="stats">
        <div>Total: {stats.total ?? 0}</div>
        <div>Open: {stats.open ?? 0}</div>
        <div>In Progress: {stats.in_progress ?? 0}</div>
        <div>Resolved: {stats.resolved ?? 0}</div>
        <div>Closed: {stats.closed ?? 0}</div>
      </div>

      <section
        style={{
            padding: "15px",
            border: "1px solid #ccc",
            borderRadius: "8px",
            marginBottom: "20px"
        }}
    >
        <h2>Live Notifications</h2>

        <p style={{
            color: socketConnected ? "green" : "red"
        }}>
            {socketConnected
                ? "● Connected"
                : "● Disconnected"}
        </p>

        {notifications.length === 0 ? (
            <p>No new notifications</p>
        ) : (
            notifications.map((notification, index) => (
                <div
                    key={index}
                    style={{
                        padding: "10px",
                        borderBottom: "1px solid #ddd"
                    }}
                >
                    🔔 {notification.message}
                </div>
            ))
        )}

        <button onClick={() => setNotifications([])}>
            Clear Notifications
        </button>

      </section>

      <section>
        <h2>Create Ticket</h2>

        <form onSubmit={handleCreateTicket}>
          <input
            placeholder="Ticket title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
          />

          <textarea
            placeholder="Describe your issue"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            required
          />

          <select
            value={priority}
            onChange={(e) => setPriority(e.target.value)}
          >
            <option value="LOW">Low</option>
            <option value="MEDIUM">Medium</option>
            <option value="HIGH">High</option>
            <option value="CRITICAL">Critical</option>
          </select>

          <button disabled={submitting}>
            {submitting ? "Creating..." : "Create Ticket"}
          </button>
        </form>
      </section>

      <section>
        <h2>Tickets</h2>

        {loading && <p>Loading tickets...</p>}

        {!loading && tickets.length === 0 && (
          <p>No tickets found.</p>
        )}

        {tickets.map((ticket) => (
          <article className="ticket" key={ticket.id}>
            <h3>#{ticket.id} — {ticket.title}</h3>

            <p>{ticket.description}</p>

            <p>Priority: {ticket.priority}</p>

            <p>Status: {ticket.status}</p>
          </article>
        ))}
      </section>
    </div>
  );
}

export default Dashboard;