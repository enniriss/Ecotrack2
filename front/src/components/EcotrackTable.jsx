import React, { useEffect, useState } from "react";
import { fetchEcotrackSummarize } from "../services/api";
import ErrorMessage from "./ErrorMessage";

export default function EcotrackTable() {
  const [data, setData] = useState([]);
  const [byDepartment, setByDepartment] = useState(true);
  const [method, setMethod] = useState("avg");
  const [error, setError] = useState("");

  useEffect(() => {
    loadData();
  }, [byDepartment, method]);

  async function loadData() {
    try {
      const result = await fetchEcotrackSummarize({ by_department: byDepartment, method });
      setData(result);
      setError("");
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div>
      <h2>Résumé Ecotrack</h2>
      {error && <ErrorMessage message={error} />}
      <div>
        <label>
          Group by Department:
          <input type="checkbox" checked={byDepartment} onChange={e => setByDepartment(e.target.checked)} />
        </label>
        <label>
          Method:
          <select value={method} onChange={e => setMethod(e.target.value)}>
            <option value="avg">Average</option>
            <option value="sum">Sum</option>
          </select>
        </label>
      </div>
      <table>
        <thead>
          <tr>
            <th>Département</th>
            <th>NO2</th>
            <th>O3</th>
            <th>PM10</th>
          </tr>
        </thead>
        <tbody>
          {data.map((row, i) => (
            <tr key={i}>
              <td>{row.dep_nb || "Global"}</td>
              <td>{row.no2}</td>
              <td>{row.o3}</td>
              <td>{row.pm10}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
