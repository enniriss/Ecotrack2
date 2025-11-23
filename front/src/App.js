import React, { useState } from "react";
import Login from "./components/Login";
import Register from "./components/Register";
import EcotrackTable from "./components/EcotrackTable";
import EcotrackForm from "./components/EcotrackForm";

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token") || "");
  const [showRegister, setShowRegister] = useState(false);

  if (!token) {
    return showRegister ? (
      <Register switchToLogin={() => setShowRegister(false)} />
    ) : (
      <Login onLogin={setToken} switchToRegister={() => setShowRegister(true)} />
    );
  }

  return (
    <div style={{ padding: "20px", fontFamily: "Arial" }}>
      <h1>Dashboard Ecotrack</h1>
      <button
        onClick={() => {
          localStorage.removeItem("token");
          setToken("");
        }}
        style={{ marginBottom: "10px" }}
      >
        Se déconnecter
      </button>
      <EcotrackForm onSuccess={() => window.location.reload()} />
      <EcotrackTable />
    </div>
  );
}
