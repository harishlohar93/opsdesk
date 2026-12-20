export function connectWebSocket(
    accessToken,
    onNotification,
    onConnectionChange
) {

    const protocol =
        window.location.protocol === "https:"
            ? "wss:"
            : "ws:";

    const url =
        `${protocol}//${window.location.host}` +
        `/ws/notifications/?token=` +
        encodeURIComponent(accessToken);

    const socket = new WebSocket(url);

    socket.onopen = () => {
        console.log("WebSocket connected");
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
