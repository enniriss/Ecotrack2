import React, { useState } from "react";
import { createOrUpdateEcotrack } from "../services/api";
import ErrorMessage from "./ErrorMessage";

export default function EcotrackForm({ onSuccess }) {
  const [form, setForm] = useState({ dep_nb: "", dep_name: "", date: "", no2: "", o3: "", pm10: "" });
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    try {
      await createOrUpdateEcotrack(form);
      setError("");
      onSuccess?.();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      {error && <ErrorMessage message={error} />}
      <input placeholder="Dep Number" value={form.dep_nb} onChange={e => setForm({ ...form, dep_nb: e.target.value })} />
      <input placeholder="Dep Name" value={form.dep_name} onChange={e => setForm({ ...form, dep_name: e.target.value })} />
      <input type="date" value={form.date} onChange={e => setForm({ ...form, date: e.target.value })} />
      <input placeholder="NO2" type="number" value={form.no2} onChange={e => setForm({ ...form, no2: e.target.value })} />
      <input placeholder="O3" type="number" value={form.o3} onChange={e => setForm({ ...form, o3: e.target.value })} />
      <input placeholder="PM10" type="number" value={form.pm10} onChange={e => setForm({ ...form, pm10: e.target.value })} />
      <button type="submit">Submit</button>
    </form>
  );
}
