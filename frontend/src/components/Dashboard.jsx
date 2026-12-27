import { useState, useEffect, useCallback, useRef } from "react";



import {
  Headset,
  LayoutDashboard,
  Ticket,
  Bell,
  LogOut,
  Plus,
  Search,
  Moon,
  Sun,
  Clock,
  CheckCircle2,
  AlertCircle,
  CircleDot,
  Archive,
  X,
  Menu,
  MessageSquare,
  Users,
  RefreshCw,
  Wifi,
  WifiOff,
} from "lucide-react";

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


// ==================== STYLES ====================

const panel =
  "rounded-2xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900";

const inputClass =
  "w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-sm text-slate-900 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-100";

const primaryButton =
  "inline-flex items-center justify-center gap-2 rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50";

const secondaryButton =
  "inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 px-4 py-2.5 text-sm font-medium text-slate-700 transition hover:bg-slate-100 disabled:opacity-50 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800";

const statusStyles = {
  OPEN: "bg-blue-100 text-blue-700 dark:bg-blue-950 dark:text-blue-300",
  IN_PROGRESS:
    "bg-amber-100 text-amber-700 dark:bg-amber-950 dark:text-amber-300",
  RESOLVED:
    "bg-emerald-100 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300",
  CLOSED:
    "bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-300",
};

const priorityStyles = {
  LOW: "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300",
  MEDIUM:
    "bg-blue-100 text-blue-700 dark:bg-blue-950 dark:text-blue-300",
  HIGH:
    "bg-orange-100 text-orange-700 dark:bg-orange-950 dark:text-orange-300",
  CRITICAL:
    "bg-red-100 text-red-700 dark:bg-red-950 dark:text-red-300",
};


// ==================== REUSABLE COMPONENTS ====================

function Badge({ value, styles }) {
  return (
    <span
      className={`inline-flex whitespace-nowrap rounded-full px-3 py-1 text-xs font-semibold ${
        styles[value] || ""
      }`}
    >
      {value?.replaceAll("_", " ")}
    </span>
  );
}


function StatCard({ label, value, icon: Icon, color }) {
  return (
    <div className={`${panel} p-5`}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            {label}
          </p>

          <h2 className="mt-2 text-3xl font-bold">
            {value ?? 0}
          </h2>
        </div>

        <div className={`rounded-xl p-3 ${color}`}>
          <Icon size={23} />
        </div>
      </div>
    </div>
  );
}


function Modal({ title, children, onClose }) {
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label={title}
        className={`${panel} max-h-[90vh] w-full max-w-xl overflow-y-auto`}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between border-b border-slate-200 p-5 dark:border-slate-800">
          <h2 className="text-xl font-semibold">
            {title}
          </h2>

          <button
            type="button"
            aria-label="Close dialog"
            onClick={onClose}
            className="rounded-lg p-2 hover:bg-slate-100 dark:hover:bg-slate-800"
          >
            <X size={20} />
          </button>
        </div>

        <div className="p-6">
          {children}
        </div>
      </div>
    </div>
  );
}


// ==================== DASHBOARD ====================

function Dashboard({ accessToken, onLogout }) {

    // Dashboard states

  const [tickets, setTickets] = useState([]);
  const [page, setPage] = useState(1);
    const [totalTickets, setTotalTickets] = useState(0);
    const [hasNext, setHasNext] = useState(false);
    const [hasPrevious, setHasPrevious] = useState(false);

    const pageSize = 10;
    const totalPages = Math.max(
    1,
    Math.ceil(totalTickets / pageSize)
    );
  const [stats, setStats] = useState({});
  const [user, setUser] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  // UI states


  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [activePage, setActivePage] = useState("dashboard");
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");

  // Create ticket states

  const [showCreateModal, setShowCreateModal] = useState(false);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [priority, setPriority] = useState("MEDIUM");
  const [submitting, setSubmitting] = useState(false);

  // Assignment states

  const [teams, setTeams] = useState([]);
  const [assigningTicket, setAssigningTicket] = useState(null);
  const [selectedTeam, setSelectedTeam] = useState("");
  const [selectedAgent, setSelectedAgent] = useState("");
  const [assigning, setAssigning] = useState(false);

  // Comment states

  const [activeCommentTicket, setActiveCommentTicket] =
    useState(null);

  const [comments, setComments] = useState([]);
  const [commentMessage, setCommentMessage] = useState("");
  const [commentSubmitting, setCommentSubmitting] =
    useState(false);

  const [commentsLoading, setCommentsLoading] = useState(false);

  // Status update state

  const [updatingTicket, setUpdatingTicket] = useState(null);

  // WebSocket states

  const [notifications, setNotifications] = useState([]);
  const [socketConnected, setSocketConnected] = useState(false);

  // User roles

  const isAdmin = user?.role === "ADMIN";
  const isAgent = user?.role === "AGENT";


  // ==================== LOAD DATA ====================

  const loadDashboard = useCallback(async () => {
    setLoading(true);

    try {
        const [ticketData, statsData] = await Promise.all([
        getTickets(accessToken, page, search, statusFilter),
        getStats(accessToken),
        ]);

        setTickets(ticketData.results);
        setTotalTickets(ticketData.count);
        setHasNext(Boolean(ticketData.next));
        setHasPrevious(Boolean(ticketData.previous));
        setStats(statsData);

    } catch (err) {
        setError(err.message);
    } finally {
        setLoading(false);
    }
}, [accessToken, page, search, statusFilter]);

    const loadDashboardRef = useRef(loadDashboard);

    useEffect(() => {
    loadDashboardRef.current = loadDashboard;
    }, [loadDashboard]);


    // Load tickets and statistics
    useEffect(() => {
    if (!accessToken) return;

    loadDashboard();
    }, [accessToken, loadDashboard]);

    // Load current user profile
    useEffect(() => {
    if (!accessToken) return;

    getCurrentUser(accessToken)
        .then(setUser)
        .catch((err) => setError(err.message));
    }, [accessToken]);

  // Load assignment options for admin

  useEffect(() => {
    if (!accessToken || !isAdmin) return;

    getAssignmentOptions(accessToken)
      .then(setTeams)
      .catch((err) => setError(err.message));

  }, [accessToken, isAdmin]);



  // ==================== WEBSOCKET ====================

  useEffect(() => {
    if (!accessToken) return;

    const socket = connectWebSocket(
      accessToken,

      (notification) => {
        setNotifications((previous) =>
          [notification, ...previous].slice(0, 10)
        );

        loadDashboardRef.current();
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


  // ==================== CREATE TICKET ====================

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
      setShowCreateModal(false);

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


  // ==================== ASSIGN TICKET ====================

  async function handleAssignTicket(event) {
    event.preventDefault();

    if (!assigningTicket || !selectedTeam || !selectedAgent) {
      return;
    }

    setError("");
    setAssigning(true);

    try {
      await assignTicket(
        accessToken,
        assigningTicket.id,
        selectedAgent,
        selectedTeam
      );

      setAssigningTicket(null);
      setSelectedTeam("");
      setSelectedAgent("");

      await loadDashboard();

    } catch (err) {
      setError(err.message);
    } finally {
      setAssigning(false);
    }
  }


  const availableAgents =
    teams.find(
      (team) => String(team.id) === selectedTeam
    )?.agents ?? [];


  function openAssignment(ticket) {
    setError("");
    setAssigningTicket(ticket);
    setSelectedTeam("");
    setSelectedAgent("");
  }


  // ==================== STATUS UPDATE ====================

  async function handleStatusUpdate(ticketId, newStatus) {
    setError("");
    setUpdatingTicket(ticketId);

    try {
      await updateTicketStatus(
        accessToken,
        ticketId,
        newStatus
      );

      await loadDashboard();

    } catch (err) {
      setError(err.message);
    } finally {
      setUpdatingTicket(null);
    }
  }


  // ==================== COMMENTS ====================

  async function handleViewComments(ticket) {
    setError("");
    setComments([]);
    setCommentMessage("");
    setActiveCommentTicket(ticket);
    setCommentsLoading(true);

    try {
      const data = await getComments(
        accessToken,
        ticket.id
      );

      setComments(data);

    } catch (err) {
      setError(err.message);
    } finally {
      setCommentsLoading(false);
    }
  }


  async function handleAddComment(event) {
    event.preventDefault();

    if (!commentMessage.trim() || !activeCommentTicket) {
      return;
    }

    setError("");
    setCommentSubmitting(true);

    try {
      const newComment = await addComment(
        accessToken,
        activeCommentTicket.id,
        commentMessage.trim()
      );

      setComments((previous) => [
        ...previous,
        newComment,
      ]);

      setCommentMessage("");

    } catch (err) {
      setError(err.message);
    } finally {
      setCommentSubmitting(false);
    }
  }


  // ==================== FILTERING ====================

  const filteredTickets = tickets;


  const navigation = [
    {
      id: "dashboard",
      label: "Dashboard",
      icon: LayoutDashboard,
    },
    {
      id: "tickets",
      label: "Tickets",
      icon: Ticket,
    },
    {
      id: "notifications",
      label: "Notifications",
      icon: Bell,
    },
  ];


  // ==================== TICKET ACTIONS ====================

  function renderTicketActions(ticket) {

    const canWork =
      isAdmin ||
      (isAgent && ticket.assigned_to === user?.id);

    const canClose =
      isAdmin ||
      ticket.created_by === user?.id;

    const busy = updatingTicket === ticket.id;

    return (
      <div className="flex flex-wrap items-center gap-2">

        {isAdmin &&
          ["OPEN", "IN_PROGRESS"].includes(ticket.status) && (
            <button
              className={secondaryButton}
              onClick={() => openAssignment(ticket)}
            >
              <Users size={15} />
              {ticket.assigned_to ? "Reassign" : "Assign"}
            </button>
          )}

        {canWork && ticket.status === "OPEN" && (
          <button
            disabled={busy}
            className={primaryButton}
            onClick={() =>
              handleStatusUpdate(ticket.id, "IN_PROGRESS")
            }
          >
            Start
          </button>
        )}

        {canWork && ticket.status === "IN_PROGRESS" && (
          <button
            disabled={busy}
            className="rounded-xl bg-emerald-600 px-3 py-2.5 text-sm font-medium text-white hover:bg-emerald-700 disabled:opacity-50"
            onClick={() =>
              handleStatusUpdate(ticket.id, "RESOLVED")
            }
          >
            Resolve
          </button>
        )}

        {canWork && ticket.status === "RESOLVED" && (
          <button
            disabled={busy}
            className={secondaryButton}
            onClick={() =>
              handleStatusUpdate(ticket.id, "IN_PROGRESS")
            }
          >
            Reopen
          </button>
        )}

        {canClose && ticket.status === "RESOLVED" && (
          <button
            disabled={busy}
            className={secondaryButton}
            onClick={() =>
              handleStatusUpdate(ticket.id, "CLOSED")
            }
          >
            Close
          </button>
        )}

        <button
          className="rounded-xl p-2.5 text-slate-500 hover:bg-slate-100 hover:text-blue-600 dark:hover:bg-slate-800"
          title="View comments"
          aria-label="View comments"
          onClick={() => handleViewComments(ticket)}
        >
          <MessageSquare size={19} />
        </button>

      </div>
    );
  }


  // ==================== MAIN UI ====================

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 dark:bg-slate-950 dark:text-slate-100">

      {/* MOBILE SIDEBAR OVERLAY */}

      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-black/40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}


      {/* SIDEBAR */}

      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-slate-200 bg-white transition-transform dark:border-slate-800 dark:bg-slate-900 lg:translate-x-0 ${
          sidebarOpen
            ? "translate-x-0"
            : "-translate-x-full"
        }`}
      >

        {/* Logo */}

        <div className="flex items-center gap-3 border-b border-slate-200 p-6 dark:border-slate-800">

          <div className="rounded-xl bg-blue-600 p-2.5 text-white">
            <Headset size={26} />
          </div>

          <div>
            <h1 className="text-xl font-bold">
              OpsDesk
            </h1>

            <p className="text-xs text-slate-500">
              Service Management
            </p>
          </div>

        </div>


        {/* Navigation */}

        <nav className="flex-1 space-y-2 p-4">

          <p className="mb-4 px-3 text-xs font-semibold uppercase tracking-wider text-slate-400">
            Workspace
          </p>

          {navigation.map((item) => (
            <button
              key={item.id}
              onClick={() => {
                setActivePage(item.id);
                setSidebarOpen(false);
              }}
              className={`flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-sm font-medium transition ${
                activePage === item.id
                  ? "bg-blue-50 text-blue-700 dark:bg-blue-950 dark:text-blue-300"
                  : "text-slate-600 hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-slate-800"
              }`}
            >
              <item.icon size={20} />

              {item.label}

              {item.id === "notifications" &&
                notifications.length > 0 && (
                  <span className="ml-auto rounded-full bg-blue-600 px-2 py-0.5 text-xs text-white">
                    {notifications.length}
                  </span>
                )}

            </button>
          ))}

        </nav>


        {/* Connection status */}

        <div className="mx-4 mb-4 rounded-xl bg-slate-50 p-4 dark:bg-slate-800">

          <div className="flex items-center gap-2 text-sm">

            {socketConnected ? (
              <Wifi size={17} className="text-emerald-500" />
            ) : (
              <WifiOff size={17} className="text-red-500" />
            )}

            <span>
              {socketConnected
                ? "Live connection"
                : "Disconnected"}
            </span>

          </div>

          <p className="mt-1 text-xs text-slate-500">
            WebSocket notifications
          </p>

        </div>


        {/* User profile */}

        <div className="border-t border-slate-200 p-4 dark:border-slate-800">

          <div className="mb-4 flex items-center gap-3">

            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-blue-100 font-bold text-blue-700 dark:bg-blue-950 dark:text-blue-300">
              {user?.username?.charAt(0).toUpperCase() || "U"}
            </div>

            <div className="min-w-0">

              <p className="truncate text-sm font-semibold">
                {user?.username || "Loading..."}
              </p>

              <p className="text-xs text-slate-500">
                {user?.role}
              </p>

            </div>

          </div>

          <button
            onClick={onLogout}
            className="flex w-full items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium text-red-600 hover:bg-red-50 dark:text-red-400 dark:hover:bg-red-950"
          >
            <LogOut size={18} />
            Logout
          </button>

        </div>

      </aside>


      {/* MAIN CONTENT */}

      <main className="min-h-screen min-w-0 lg:ml-64">

        {/* TOP HEADER */}

        <header className="sticky top-0 z-20 flex items-center justify-between gap-3 border-b border-slate-200 bg-white/95 px-4 py-4 backdrop-blur-md dark:border-slate-800 dark:bg-slate-900/95 sm:px-8">

          <div className="flex items-center gap-3">

            <button
              className="rounded-lg p-2 lg:hidden"
              aria-label="Open menu"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu size={24} />
            </button>

            <div>
              <h2 className="text-lg font-semibold capitalize">
                {activePage}
              </h2>

              <p className="hidden text-xs text-slate-500 sm:block">
                Manage your support workspace
              </p>
            </div>

          </div>

          <div className="flex items-center gap-2">

            <button
              aria-label="Notifications"
              onClick={() => setActivePage("notifications")}
              className="relative rounded-xl border border-slate-200 p-2.5 hover:bg-slate-100 dark:border-slate-700 dark:hover:bg-slate-800"
            >
              <Bell size={20} />

              {notifications.length > 0 && (
                <span className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-red-500" />
              )}
            </button>

            {user?.role === "CUSTOMER" && (
                <button
                    className={primaryButton}
                    onClick={() => setShowCreateModal(true)}
                >
                    <Plus size={18} />
                    New Ticket
                </button>
            )}

          </div>

        </header>


        <div className="w-full max-w-none space-y-7 p-4 sm:p-8">

          {/* ERROR MESSAGE */}

          {error && (
            <div className="flex items-center gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700 dark:border-red-900 dark:bg-red-950 dark:text-red-300">
              <AlertCircle size={20} />

              <span className="flex-1 break-all">
                {error}
              </span>

              <button
                aria-label="Dismiss error"
                onClick={() => setError("")}
              >
                <X size={18} />
              </button>
            </div>
          )}


          {/* DASHBOARD OVERVIEW */}

          {activePage === "dashboard" && (
            <>

              <div>
                <h1 className="text-2xl font-bold sm:text-3xl">
                  Welcome back, {user?.first_name || user?.username || "User"}
                </h1>

                <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
                  Here is an overview of your support workspace.
                </p>
              </div>


              {/* STATISTICS CARDS */}

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-5">

                <StatCard
                  label="Total Tickets"
                  value={stats.total}
                  icon={Ticket}
                  color="bg-violet-100 text-violet-600 dark:bg-violet-950 dark:text-violet-300"
                />

                <StatCard
                  label="Open"
                  value={stats.open}
                  icon={CircleDot}
                  color="bg-blue-100 text-blue-600 dark:bg-blue-950 dark:text-blue-300"
                />

                <StatCard
                  label="In Progress"
                  value={stats.in_progress}
                  icon={Clock}
                  color="bg-amber-100 text-amber-600 dark:bg-amber-950 dark:text-amber-300"
                />

                <StatCard
                  label="Resolved"
                  value={stats.resolved}
                  icon={CheckCircle2}
                  color="bg-emerald-100 text-emerald-600 dark:bg-emerald-950 dark:text-emerald-300"
                />

                <StatCard
                  label="Closed"
                  value={stats.closed}
                  icon={Archive}
                  color="bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300"
                />

              </div>


              {/* TICKET DISTRIBUTION */}

              <div className={`${panel} p-6`}>

                <h2 className="text-lg font-semibold">
                  Ticket Overview
                </h2>

                <p className="mb-6 mt-1 text-sm text-slate-500">
                  Distribution of tickets by current status
                </p>

                {[
                  ["Open", stats.open, "bg-blue-500"],
                  ["In Progress", stats.in_progress, "bg-amber-500"],
                  ["Resolved", stats.resolved, "bg-emerald-500"],
                  ["Closed", stats.closed, "bg-slate-500"],
                ].map(([label, value, color]) => (

                  <div key={label} className="mb-4">

                    <div className="mb-2 flex justify-between text-sm">
                      <span>{label}</span>
                      <span className="font-semibold">
                        {value ?? 0}
                      </span>
                    </div>

                    <div className="h-2.5 overflow-hidden rounded-full bg-slate-100 dark:bg-slate-800">

                      <div
                        className={`h-full rounded-full transition-all ${color}`}
                        style={{
                          width: `${
                            stats.total
                              ? ((value ?? 0) / stats.total) * 100
                              : 0
                          }%`,
                        }}
                      />

                    </div>

                  </div>
                ))}

              </div>

            </>
          )}


          {/* TICKET TABLE */}

          {(activePage === "dashboard" ||
            activePage === "tickets") && (

            <section className={panel}>

              <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 p-5 dark:border-slate-800">

                <div>
                  <h2 className="text-lg font-semibold">
                    {activePage === "dashboard"
                      ? "Recent Tickets"
                      : "Tickets"}
                  </h2>

                  <p className="mt-1 text-sm text-slate-500">
                    Manage and track support requests
                  </p>
                </div>

                <button
                  className={secondaryButton}
                  disabled={loading}
                  onClick={() => {
                    setError("");
                    loadDashboard();
                  }}
                >
                  <RefreshCw
                    size={16}
                    className={loading ? "animate-spin" : ""}
                  />
                  Refresh
                </button>

              </div>


              {/* SEARCH AND FILTER */}

              <div className="flex flex-col gap-3 p-5 sm:flex-row">

                <div className="relative flex-1">

                  <input
                    className={`${inputClass} pl-10`}
                    placeholder=" Search tickets..."
                    value={search}
                    onChange={(e) => {
                        setSearch(e.target.value);
                        setPage(1);
                    }}
                  />

                </div>

                <select
                  className={`${inputClass} sm:w-48`}
                  value={statusFilter}
                  onChange={(e) => {
                    setStatusFilter(e.target.value);
                    setPage(1);
                }}
                >
                  <option value="ALL">All statuses</option>
                  <option value="OPEN">Open</option>
                  <option value="IN_PROGRESS">In Progress</option>
                  <option value="RESOLVED">Resolved</option>
                  <option value="CLOSED">Closed</option>
                </select>

              </div>


              {/* TABLE */}

              <div className="overflow-x-auto">

                <table className="w-full text-left text-sm">

                  <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500 dark:bg-slate-800/50 dark:text-slate-400">

                    <tr>
                      <th className="px-5 py-4">Ticket</th>
                      <th className="px-5 py-4">Priority</th>
                      <th className="px-5 py-4">Status</th>
                      <th className="px-5 py-4">Agent</th>
                      <th className="px-5 py-4">Actions</th>
                    </tr>

                  </thead>

                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">

                    {filteredTickets.map((ticket) => (

                      <tr
                        key={ticket.id}
                        className="transition hover:bg-slate-50 dark:hover:bg-slate-800/40"
                      >

                        <td className="min-w-64 px-5 py-5">

                          <p className="text-xs font-medium text-blue-600 dark:text-blue-400">
                            #{ticket.id}
                          </p>

                          <p className="mt-1 font-semibold">
                            {ticket.title}
                          </p>

                          <p
                            className="mt-1 max-w-xs truncate text-xs text-slate-500"
                            title={ticket.description}
                          >
                            {ticket.description}
                          </p>

                        </td>

                        <td className="px-5 py-5">
                          <Badge
                            value={ticket.priority}
                            styles={priorityStyles}
                          />
                        </td>

                        <td className="px-5 py-5">
                          <Badge
                            value={ticket.status}
                            styles={statusStyles}
                          />
                        </td>

                        <td className="whitespace-nowrap px-5 py-5 text-slate-500">

                          {ticket.assigned_to
                            ? (
                                teams
                                  .flatMap((team) => team.agents)
                                  .find(
                                    (agent) =>
                                      agent.id === ticket.assigned_to
                                  )?.username
                                || `Agent #${ticket.assigned_to}`
                              )
                            : "Unassigned"}

                        </td>

                        <td className="min-w-52 px-5 py-5">
                          {renderTicketActions(ticket)}
                        </td>

                      </tr>

                    ))}

                  </tbody>

                </table>

              </div>


              {/* EMPTY STATE */}

              {loading && (
                <div className="p-10 text-center text-sm text-slate-500">
                  Loading tickets...
                </div>
              )}

              {!loading && filteredTickets.length === 0 && (
                <div className="flex flex-col items-center p-12">

                  <Ticket
                    size={40}
                    className="mb-4 text-slate-300"
                  />

                  <p className="font-medium">
                    No tickets found
                  </p>

                  <p className="mt-1 text-sm text-slate-500">
                    Create a ticket or change your filters.
                  </p>

                </div>
              )}

              <div className="flex flex-wrap items-center justify-between gap-4 border-t border-slate-800 p-5">

                <p className="text-sm text-slate-400">
                    Showing {totalTickets === 0 ? 0 : (page - 1) * pageSize + 1}
                    {" - "}
                    {Math.min(page * pageSize, totalTickets)}
                    {" of "}
                    {totalTickets} tickets
                </p>

                <div className="flex items-center gap-3">

                    <button
                    className={secondaryButton}
                    disabled={!hasPrevious || loading}
                    onClick={() => setPage((previous) => previous - 1)}
                    >
                    Previous
                    </button>

                    <span className="text-sm text-slate-400">
                    Page {page} of {totalPages}
                    </span>

                    <button
                    className={secondaryButton}
                    disabled={!hasNext || loading}
                    onClick={() => setPage((previous) => previous + 1)}
                    >
                    Next
                    </button>

                </div>

                </div>

            </section>
          )}


          {/* NOTIFICATIONS PAGE */}

          {activePage === "notifications" && (

            <section className={panel}>

              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 p-6 dark:border-slate-800">

                <div>
                  <h2 className="text-xl font-semibold">
                    Notifications
                  </h2>

                  <p className="mt-1 text-sm text-slate-500">
                    Real-time updates from your workspace
                  </p>
                </div>

                <button
                  className={secondaryButton}
                  onClick={() => setNotifications([])}
                >
                  Clear All
                </button>

              </div>

              {notifications.length === 0 ? (

                <div className="flex flex-col items-center p-16">

                  <Bell
                    size={42}
                    className="mb-4 text-slate-300"
                  />

                  <p className="font-medium">
                    You're all caught up
                  </p>

                  <p className="mt-1 text-sm text-slate-500">
                    New notifications will appear here.
                  </p>

                </div>

              ) : (

                notifications.map((notification, index) => (

                  <div
                    key={index}
                    className="flex items-start gap-4 border-b border-slate-100 p-5 dark:border-slate-800"
                  >

                    <div className="rounded-xl bg-blue-100 p-3 text-blue-600 dark:bg-blue-950 dark:text-blue-300">
                      <Bell size={19} />
                    </div>

                    <div>
                      <p className="text-sm font-medium">
                        {notification.message}
                      </p>

                      <p className="mt-1 text-xs text-slate-500">
                        Live update
                      </p>
                    </div>

                  </div>

                ))

              )}

            </section>
          )}

        </div>

      </main>


      {/* ==================== CREATE TICKET MODAL ==================== */}

      {user?.role === "CUSTOMER" && showCreateModal && (

        <Modal
          title="Create New Ticket"
          onClose={() => {
            if (!submitting) setShowCreateModal(false);
          }}
        >

          <form
            onSubmit={handleCreateTicket}
            className="space-y-5"
          >

            {error && (
              <p className="break-all text-sm text-red-500">
                {error}
              </p>
            )}

            <div>

              <label className="mb-2 block text-sm font-medium">
                Ticket Title
              </label>

              <input
                className={inputClass}
                placeholder="Briefly describe your issue"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                minLength={5}
                maxLength={200}
                required
              />

            </div>

            <div>

              <label className="mb-2 block text-sm font-medium">
                Description
              </label>

              <textarea
                className={inputClass}
                rows={5}
                placeholder="Provide more details about the problem..."
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                minLength={priority === "CRITICAL" ? 50 : 20}
                required
              />

            </div>

            <div>

              <label className="mb-2 block text-sm font-medium">
                Priority
              </label>

              <select
                className={inputClass}
                value={priority}
                onChange={(e) => setPriority(e.target.value)}
              >
                <option value="LOW">Low</option>
                <option value="MEDIUM">Medium</option>
                <option value="HIGH">High</option>
                <option value="CRITICAL">Critical</option>
              </select>

            </div>

            <div className="flex justify-end gap-3 pt-3">

              <button
                type="button"
                className={secondaryButton}
                disabled={submitting}
                onClick={() => setShowCreateModal(false)}
              >
                Cancel
              </button>

              <button
                type="submit"
                className={primaryButton}
                disabled={submitting}
              >
                <Plus size={18} />

                {submitting
                  ? "Creating..."
                  : "Create Ticket"}

              </button>

            </div>

          </form>

        </Modal>
      )}


      {/* ==================== ASSIGNMENT MODAL ==================== */}

      {assigningTicket && (

        <Modal
          title={`${assigningTicket.assigned_to ? "Reassign" : "Assign"} Ticket #${assigningTicket.id}`}
          onClose={() => {
            if (!assigning) setAssigningTicket(null);
          }}
        >

          <form
            onSubmit={handleAssignTicket}
            className="space-y-5"
          >

            <p className="text-sm text-slate-500">
              {assigningTicket.title}
            </p>

            {error && (
              <p className="break-all text-sm text-red-500">
                {error}
              </p>
            )}

            <div>

              <label className="mb-2 block text-sm font-medium">
                Select Team
              </label>

              <select
                className={inputClass}
                value={selectedTeam}
                disabled={assigning}
                onChange={(e) => {
                  setSelectedTeam(e.target.value);
                  setSelectedAgent("");
                }}
                required
              >

                <option value="">Choose a team</option>

                {teams.map((team) => (
                  <option key={team.id} value={team.id}>
                    {team.name}
                  </option>
                ))}

              </select>

            </div>

            <div>

              <label className="mb-2 block text-sm font-medium">
                Select Agent
              </label>

              <select
                className={inputClass}
                value={selectedAgent}
                disabled={!selectedTeam || assigning}
                onChange={(e) => setSelectedAgent(e.target.value)}
                required
              >

                <option value="">Choose an agent</option>

                {availableAgents.map((agent) => (
                  <option key={agent.id} value={agent.id}>
                    {agent.username}
                  </option>
                ))}

              </select>

              {selectedTeam && availableAgents.length === 0 && (
                <p className="mt-2 text-xs text-amber-600">
                  No active agents available in this team.
                </p>
              )}

            </div>

            <div className="flex justify-end gap-3 pt-3">

              <button
                type="button"
                className={secondaryButton}
                disabled={assigning}
                onClick={() => setAssigningTicket(null)}
              >
                Cancel
              </button>

              <button
                type="submit"
                className={primaryButton}
                disabled={
                  !selectedTeam ||
                  !selectedAgent ||
                  assigning
                }
              >
                <Users size={18} />

                {assigning
                  ? "Assigning..."
                  : "Confirm Assignment"}

              </button>

            </div>

          </form>

        </Modal>
      )}


      {/* ==================== COMMENTS MODAL ==================== */}

      {activeCommentTicket && (

        <Modal
          title={`Ticket #${activeCommentTicket.id}`}
          onClose={() => {
            if (!commentSubmitting && !commentsLoading) {
              setActiveCommentTicket(null);
            }
          }}
        >

          <div className="mb-5">

            <h3 className="text-lg font-semibold">
              {activeCommentTicket.title}
            </h3>

            <p className="mt-2 whitespace-pre-wrap text-sm text-slate-500 dark:text-slate-400">
              {activeCommentTicket.description}
            </p>

            <div className="mt-3 flex gap-2">

              <Badge
                value={activeCommentTicket.status}
                styles={statusStyles}
              />

              <Badge
                value={activeCommentTicket.priority}
                styles={priorityStyles}
              />

            </div>

          </div>

          <div className="border-t border-slate-200 pt-5 dark:border-slate-800">

            <h3 className="mb-4 flex items-center gap-2 font-semibold">
              <MessageSquare size={19} />
              Comments ({comments.length})
            </h3>

            {error && (
              <p className="mb-3 break-all text-sm text-red-500">
                {error}
              </p>
            )}

            <div className="max-h-72 space-y-4 overflow-y-auto">

              {commentsLoading && (
                <p className="text-sm text-slate-500">
                  Loading comments...
                </p>
              )}

              {!commentsLoading && comments.length === 0 && (
                <p className="rounded-xl bg-slate-50 p-5 text-center text-sm text-slate-500 dark:bg-slate-800">
                  No comments yet. Start the conversation.
                </p>
              )}

              {comments.map((comment) => (

                <div
                  key={comment.id}
                  className="flex items-start gap-3"
                >

                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-blue-100 text-sm font-bold text-blue-600 dark:bg-blue-950 dark:text-blue-300">
                    {comment.username?.charAt(0).toUpperCase() || "U"}
                  </div>

                  <div className="min-w-0 flex-1 rounded-xl bg-slate-50 p-4 dark:bg-slate-800">

                    <div className="flex flex-wrap items-center justify-between gap-2">

                      <p className="text-sm font-semibold">
                        {comment.username}
                      </p>

                      <p className="text-xs text-slate-500">
                        {new Date(comment.created_at).toLocaleString()}
                      </p>

                    </div>

                    <p className="mt-2 whitespace-pre-wrap break-words text-sm text-slate-600 dark:text-slate-300">
                      {comment.message}
                    </p>

                  </div>

                </div>

              ))}

            </div>


            {/* Add Comment */}

            <form
              onSubmit={handleAddComment}
              className="mt-5 space-y-3"
            >

              <textarea
                className={inputClass}
                placeholder="Write your comment..."
                rows={3}
                value={commentMessage}
                onChange={(e) => setCommentMessage(e.target.value)}
                disabled={commentsLoading || commentSubmitting}
              />

              <button
                type="submit"
                className={primaryButton}
                disabled={
                  !commentMessage.trim() ||
                  commentSubmitting ||
                  commentsLoading
                }
              >
                <MessageSquare size={17} />

                {commentSubmitting
                  ? "Posting..."
                  : "Add Comment"}

              </button>

            </form>

          </div>

        </Modal>
      )}

    </div>
  );
}

export default Dashboard;
