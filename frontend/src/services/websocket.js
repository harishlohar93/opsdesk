export function connectWebSocket(
    accessToken,
    onNotification,
    onConnectionChange
) {

    const protocol =
        window.location.protocol === "https:"
            ? "wss:"
            : "ws:";

    const baseUrl =
        import.meta.env.VITE_WS_URL ||
        `${protocol}//${window.location.host}`;

    const socket = new WebSocket(
        `${baseUrl}/ws/notifications/?token=${encodeURIComponent(accessToken)}`
    );

    socket.onopen = () => {
        onConnectionChange(true);
    };

    socket.onmessage = (event) => {

        const data = JSON.parse(event.data);

        if (
            data.type !== "connection" &&
            data.type !== "pong"
        ) {
            onNotification(data);
        }
    };

    socket.onclose = () => {
        console.log("WebSocket disconnected");
        onConnectionChange(false);
    };

    socket.onerror = () => {
        console.error("WebSocket connection error");
    };

    return socket;
}
