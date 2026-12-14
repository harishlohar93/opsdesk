import { useState } from "react";
import { login } from "../services/api";

function Login({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();

    setError("");
    setLoading(true);

    try {
      const tokens = await login(username, password);

      onLogin(tokens);
    } catch (err) {
      setError(err.message);
    } finally {
      setPassword("");
      setLoading(false);
    }
  }

  return (
    <div className="login-container">
      <h1>OpsDesk</h1>
      <h2>Sign in</h2>

      <form onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          autoComplete="username"
          required
        />

        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          autoComplete="current-password"
          required
        />

        <button disabled={loading}>
          {loading ? "Signing in..." : "Login"}
        </button>
      </form>

      {error && <p className="error">{error}</p>}
    </div>
  );
}

export default Login;