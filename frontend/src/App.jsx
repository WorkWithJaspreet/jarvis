import { useState } from "react";
const API = "http://127.0.0.1:8000";
const KEY = import.meta.env.VITE_JARVIS_KEY; // local use only: not secret in a browser bundle
const post = (path, body) =>
  fetch(API + path, {
    method: "POST", headers: { "Content-Type": "application/json", "X-API-Key": KEY },
    body: JSON.stringify(body)
  }).then((r) => r.json());
export default function App() {
  const [msgs, setMsgs] = useState([]);
  const [input, setInput] = useState("");
  const [pending, setPending] = useState(null);
  const [busy, setBusy] = useState(false);
  const thread = "web";
  const handle = (res) => {
    if (res.status === "needs_approval") setPending(res.actions);
    else {
      setPending(null);
      setMsgs((m) => [...m, { who: "jarvis", text: res.reply ?? res.detail ?? "Error" }]);
    }
    setBusy(false);
  };
  const send = async () => {
    if (!input.trim() || busy) return;
    setMsgs((m) => [...m, { who: "you", text: input }]); setBusy(true);
    const message = input; setInput("");
    handle(await post("/chat", { message, thread_id: thread }));
  };
  const decide = async (approve) => {
    setBusy(true);
    handle(await post("/approve", { thread_id: thread, approve }));
  };
  return (
    <div style={{ maxWidth: 720, margin: "2rem auto", fontFamily: "system-ui" }}>
      <h2>Jarvis</h2>
      {msgs.map((m, i) => <p key={i}><b>{m.who}:</b> {m.text}</p>)}
      {pending && (
        <div style={{ border: "2px solid #E8A317", padding: 12, margin: "12px 0" }}>
          <b>Approval needed</b>
          {pending.map((a, i) => <pre key={i}>{a.name}({JSON.stringify(a.args, null, 1)})</pre>)}
          <button onClick={() => decide(true)}>Approve</button>{" "}
          <button onClick={() => decide(false)}>Reject</button>
        </div>
      )}
      <input value={input} onChange={(e) => setInput(e.target.value)}
        onKeyDown={(e) => e.key === "Enter" && send()} style={{ width: "80%" }}
        placeholder={busy ? "Jarvis is working..." : "Ask Jarvis"} disabled={busy || !!pending} />
      <button onClick={send} disabled={busy || !!pending}>Send</button>
    </div>
  );
}