import React, { useState } from "react";
import { login } from "../services/api";
import ErrorMessage from "./ErrorMessage";

export default function Login({ onLogin, switchToRegister }) {
  const [email, setGmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
    
  async function handleSubmit(e) {

    e.preventDefault();
    try {
      const data = await login(email, password);
      localStorage.setItem("token", data.access_token);
      setError("");
      onLogin(data.access_token);
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div>
      <h2>Connexion</h2>
      {error && <ErrorMessage message={error} />}
      <form onSubmit={handleSubmit}>
        <input placeholder="email" value={email} onChange={e => setGmail(e.target.value)} />
        <input type="password" placeholder="Password" value={password} onChange={e => setPassword(e.target.value)} />
        <button type="submit">Se connecter</button>
      </form>
      <p>
        Pas de compte ? <button onClick={switchToRegister}>S'inscrire</button>
      </p>
    </div>
  );
}
