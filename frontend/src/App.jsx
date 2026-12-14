import { useState } from "react";

import Login from "./components/Login";
import Dashboard from "./components/Dashboard";

import {
  logout,
  refreshAccessToken,
} from "./services/api";

import "./App.css";

function App() {
  const [tokens, setTokens] = useState(null);
  const [notice, setNotice] = useState("");

  function handleLogin(newTokens) {
    setNotice("");
    setTokens(newTokens);
  }

  async function handleLogout() {
    try {
      await logout(tokens.access, tokens.refresh);
    } catch (err) {
      if (err.status === 401) {
        try {
          const fresh = await refreshAccessToken(
            tokens.refresh
          );

          await logout(
            fresh.access,
            fresh.refresh ?? tokens.refresh
          );
        } catch {
          setNotice(
            "Signed out locally. Server-side revocation could not be confirmed."
          );
        }
      } else {
        setNotice(
          "Signed out locally. Server-side revocation could not be confirmed."
        );
      }
    } finally {
      setTokens(null);
    }
  }

  return (
    <div className="app">
      {notice && <p className="error">{notice}</p>}

      {!tokens ? (
        <Login onLogin={handleLogin} />
      ) : (
        <Dashboard
          accessToken={tokens.access}
          onLogout={handleLogout}
        />
      )}
    </div>
  );
}

export default App;