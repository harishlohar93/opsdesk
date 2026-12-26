import { useState, useEffect } from "react";
import { connectWebSocket } from "../services/websocket";
import {
  getTickets,
  getStats,
  createTicket,
  getCurrentUser,
  updateTicketStatus,
  assignTicket,
  getAssignmentOptions,
  getComments,
  addComment,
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
  const [user, setUser] = useState(null);

  const [teams, setTeams] = useState([]);
  const [assigningTicket, setAssigningTicket] = useState(null);
  const [selectedTeam, setSelectedTeam] = useState("");
  const [selectedAgent, setSelectedAgent] = useState("");

  const [activeCommentTicket, setActiveCommentTicket] =
    useState(null);

  const [comments, setComments] = useState([]);

  const [commentMessage, setCommentMessage] = useState("");

  const [commentSubmitting, setCommentSubmitting] =
      useState(false);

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
    if (user?.role !== "ADMIN") return;

    getAssignmentOptions(accessToken)
        .then(setTeams)
        .catch((err) => setError(err.message));

  }, [user, accessToken]);

  useEffect(() => {
    loadDashboard();
  }, [accessToken]);


  useEffect(() => {
    if (!accessToken) return;

    getCurrentUser(accessToken)
        .then(setUser)
        .catch((err) => setError(err.message));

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

  
  const isAdmin = user?.role === "ADMIN";
  const isAgent = user?.role === "AGENT";
  const isCustomer = user?.role === "CUSTOMER";

  async function handleAssignTicket(ticketId) {

    if (!selectedTeam || !selectedAgent) {
        setError("Please select a team and agent.");
        return;
    }

    setError("");

    try {
        await assignTicket(
            accessToken,
            ticketId,
            selectedAgent,
            selectedTeam
        );

        setAssigningTicket(null);
        setSelectedTeam("");
        setSelectedAgent("");

        await loadDashboard();

    } catch (err) {
        setError(err.message);
    }
  }

  async function handleStatusUpdate(ticketId, newStatus) {
    setError("");

    try {
        await updateTicketStatus(
            accessToken,
            ticketId,
            newStatus
        );

        await loadDashboard();

    } catch (err) {
        setError(err.message);
    }
  }
  const availableAgents = teams.find(
    (team) => String(team.id) === selectedTeam
  )?.agents ?? [];
  
  async function handleViewComments(ticketId) {

    if (activeCommentTicket === ticketId) {
        setActiveCommentTicket(null);
        return;
    }

    setError("");
    setComments([]);
    setCommentMessage("");

    try {
        const data = await getComments(
            accessToken,
            ticketId
        );

        setComments(data);
        setActiveCommentTicket(ticketId);

    } catch (err) {
        setError(err.message);
    }
  }

  async function handleAddComment(ticketId) {

    if (!commentMessage.trim()) return;

    setError("");
    setCommentSubmitting(true);

    try {
        const newComment = await addComment(
            accessToken,
            ticketId,
            commentMessage.trim()
        );

        setComments((previous) => [
            ...previous,
            newComment
        ]);

        setCommentMessage("");

    } catch (err) {
        setError(err.message);
    } finally {
        setCommentSubmitting(false);
    }
  }
  return (
    <div className="dashboard">
      <header>
        <h1>OpsDesk Dashboard</h1>

        <button onClick={onLogout}>
          Logout
        </button>
        {user && (
        <div>
            <h2>Welcome, {user.username}</h2>
            <p>Role: {user.role}</p>
        </div>
        )}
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
            <p>Assigned Agent: {ticket.assigned_to ?? "Unassigned"}</p>

            <div style={{
                display: "flex",
                gap: "10px",
                flexWrap: "wrap"
            }}>

                {isAdmin &&
                    ["OPEN", "IN_PROGRESS"].includes(ticket.status) && (
                    <button onClick={() => {
                        setAssigningTicket(ticket.id);
                        setSelectedTeam("");
                        setSelectedAgent("");
                    }}>
                        Assign Ticket
                    </button>
                )}

                {isAdmin && assigningTicket === ticket.id && (
                    <div style={{
                        width: "100%",
                        padding: "15px",
                        border: "1px solid #475569",
                        borderRadius: "8px",
                        display: "flex",
                        flexDirection: "column",
                        gap: "10px"
                    }}>
                        <label>Select Team</label>

                        <select
                            value={selectedTeam}
                            onChange={(e) => {
                                setSelectedTeam(e.target.value);
                                setSelectedAgent("");
                            }}
                        >
                            <option value="">Choose Team</option>

                            {teams.map((team) => (
                                <option key={team.id} value={team.id}>
                                    {team.name}
                                </option>
                            ))}
                        </select>

                        <label>Select Agent</label>

                        <select
                            value={selectedAgent}
                            disabled={!selectedTeam}
                            onChange={(e) =>
                                setSelectedAgent(e.target.value)
                            }
                        >
                            <option value="">Choose Agent</option>

                            {availableAgents.map((agent) => (
                                <option key={agent.id} value={agent.id}>
                                    {agent.username}
                                </option>
                            ))}
                        </select>

                        {selectedTeam && availableAgents.length === 0 && (
                            <p>No active agents available in this team.</p>
                        )}

                        <button
                            disabled={!selectedTeam || !selectedAgent}
                            onClick={() => handleAssignTicket(ticket.id)}
                        >
                            Confirm Assignment
                        </button>

                        <button onClick={() => setAssigningTicket(null)}>
                            Cancel
                        </button>
                    </div>
                )}

                {(isAdmin ||
                    (isAgent && ticket.assigned_to === user?.id)) &&
                    ticket.status === "OPEN" && (
                    <button
                        onClick={() =>
                            handleStatusUpdate(ticket.id, "IN_PROGRESS")
                        }
                    >
                        Start Progress
                    </button>
                )}

                {(isAdmin ||
                    (isAgent && ticket.assigned_to === user?.id)) &&
                    ticket.status === "IN_PROGRESS" && (
                    <button
                        onClick={() =>
                            handleStatusUpdate(ticket.id, "RESOLVED")
                        }
                    >
                        Resolve Ticket
                    </button>
                )}

                {(isAdmin ||
                    (isAgent && ticket.assigned_to === user?.id)) &&
                    ticket.status === "RESOLVED" && (
                    <button
                        onClick={() =>
                            handleStatusUpdate(ticket.id, "IN_PROGRESS")
                        }
                    >
                        Reopen Ticket
                    </button>
                )}

                {(isAdmin || ticket.created_by === user?.id) &&
                    ticket.status === "RESOLVED" && (
                    <button
                        onClick={() =>
                            handleStatusUpdate(ticket.id, "CLOSED")
                        }
                    >
                        Close Ticket
                    </button>
                )}

            </div>

            <button
                disabled={commentSubmitting}
                onClick={() => handleViewComments(ticket.id)}
            >
                {activeCommentTicket === ticket.id
                    ? "Hide Comments"
                    : "View Comments"}
            </button>

            {activeCommentTicket === ticket.id && (

                <div style={{
                    marginTop: "15px",
                    padding: "15px",
                    border: "1px solid #475569",
                    borderRadius: "8px"
                }}>

                    <h3>Comments ({comments.length})</h3>

                    {comments.length === 0 && (
                        <p>No comments yet.</p>
                    )}

                    {comments.map((comment) => (

                        <div
                            key={comment.id}
                            style={{
                                padding: "10px",
                                borderBottom: "1px solid #475569"
                            }}
                        >
                            <strong>{comment.username}</strong>

                            <p>{comment.message}</p>

                            <small>
                                {new Date(
                                    comment.created_at
                                ).toLocaleString()}
                            </small>

                        </div>
                    ))}

                    <textarea
                        placeholder="Write a comment..."
                        value={commentMessage}
                        onChange={(e) =>
                            setCommentMessage(e.target.value)
                        }
                    />

                    <button
                        disabled={
                            commentSubmitting ||
                            !commentMessage.trim()
                        }
                        onClick={() =>
                            handleAddComment(ticket.id)
                        }
                    >
                        {commentSubmitting
                            ? "Posting..."
                            : "Add Comment"}
                    </button>

                </div>
              )}
          </article>
        ))}
      </section>
    </div>
  );
}

export default Dashboard;