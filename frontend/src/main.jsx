import { useState } from "react";
import { createRoot } from "react-dom/client";
import normal from "../../backend/recap/fixtures/normal.json";
import blowout from "../../backend/recap/fixtures/blowout.json";
import trap from "../../backend/recap/fixtures/trap.json";
import "./style.css";

const samples = { "Full box score": normal, "Final score only": blowout, "Missing star line": trap };
const show = (g) => JSON.stringify(g, null, 2);
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

function Marked({ result }) {
  const bad = [...result.flagged_numbers, ...result.meta.flagged_claims];
  const all = [...bad, ...result.verified_numbers].sort((a, b) => b.length - a.length);
  if (!all.length) return result.recap;
  const re = new RegExp(`(?<![\\w.])(${all.map(esc).join("|")})(?!\\w|\\.\\d)`, "g");
  return result.recap.split(re).map((part, i) =>
    i % 2 ? <mark key={i} className={bad.includes(part) ? "bad" : "ok"}>{part}</mark> : part);
}

function App() {
  const [text, setText] = useState(show(normal));
  const [style, setStyle] = useState("wire");
  const [state, setState] = useState({});

  async function write() {
    setState({ busy: true });
    try {
      const game = JSON.parse(text);
      const res = await fetch("/api/recap/", { method: "POST",
        headers: { "Content-Type": "application/json" }, body: JSON.stringify({ game, style }) });
      const body = await res.json();
      setState(res.ok ? { result: body } : { error: show(body) });
    } catch (e) {
      setState({ error: e.message });
    }
  }
  const { busy, result, error } = state;
  return (
    <main>
      <h1>AI Sports Recap</h1>
      <p>Every number is checked against your game data.</p>
      <div className="row">
        {Object.entries(samples).map(([k, g]) =>
          <button key={k} onClick={() => { setText(show(g)); setState({}); }}>{k}</button>)}
      </div>
      <textarea aria-label="Game data (JSON)" value={text} onChange={(e) => setText(e.target.value)} rows={14} />
      <div className="row">
        <select aria-label="Style" value={style} onChange={(e) => setStyle(e.target.value)}>
          <option value="wire">Wire</option><option value="analyst">Analyst</option><option value="fan">Fan</option>
        </select>
        <button className="go" onClick={write} disabled={busy}>{busy ? "Writing…" : "Write recap"}</button>
      </div>
      {error && <pre role="alert">{error}</pre>}
      {result && <article>
        <h2>{result.meta.validation === "passed" ? "All checks passed" : "Check the circled items before using this"}</h2>
        <p><Marked result={result} /></p>
      </article>}
    </main>
  );
}
createRoot(document.getElementById("root")).render(<App />);
