import React, { useState } from "react";
import { register } from "../services/api";
import ErrorMessage from "./ErrorMessage";

export default function Register({ switchToLogin }) {
  const [gmail, setGmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    try {
      await register(gmail, password);
      setError("");
      setSuccess("Inscription réussie ! Vous pouvez vous connecter.");
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div>
      <h2>Inscription</h2>
      {error && <ErrorMessage message={error} />}
      {success && <div style={{ color: "green" }}>{success}</div>}
      <form onSubmit={handleSubmit}>
        <input placeholder="Gmail" value={gmail} onChange={e => setGmail(e.target.value)} />
        <input type="password" placeholder="Password" value={password} onChange={e => setPassword(e.target.value)} />
        <button type="submit">S'inscrire</button>
      </form>
      <p>
        Déjà un compte ? <button onClick={switchToLogin}>Se connecter</button>
      </p>
    </div>
  );
}
