import { useState } from "react";

import Login from "./components/Login";
import Register from "./components/Register";
import Dashboard from "./components/Dashboard";

import {
  logout,
  refreshAccessToken,
} from "./services/api";

import "./App.css";

function App() {

  const [tokens, setTokens] = useState(null);
  const [notice, setNotice] = useState("");
  const [authPage, setAuthPage] = useState("login");

  function handleLogin(newTokens) {
    setNotice("");
    setTokens(newTokens);
  }

  function handleRegistered() {
    setNotice(
      "Account created successfully! You can now sign in."
    );

    setAuthPage("login");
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
      setAuthPage("login");
    }
  }

  return (
    <div className="app">

      {tokens ? (

        <Dashboard
          accessToken={tokens.access}
          onLogout={handleLogout}
        />

      ) : authPage === "register" ? (

        <Register
          onBackToLogin={() => setAuthPage("login")}
          onRegistered={handleRegistered}
        />

      ) : (

        <Login
          onLogin={handleLogin}
          notice={notice}
          onRegister={() => {
            setNotice("");
            setAuthPage("register");
          }}
        />

      )}

    </div>
  );
}

export default App;