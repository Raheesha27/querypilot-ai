import { useState } from "react";

type Reply = { answer: string; status?: string; approval_id?: string };

async function post(url: string, body?: FormData) {
  const res = await fetch(url, { method: "POST", body });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || "Request failed");
  return data;
}

export default function App() {
  const [question, setQuestion] = useState("");
  const [reply, setReply] = useState<Reply | null>(null);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  async function run(task: () => Promise<void>) {
    setBusy(true);
    setMessage("");
    try {
      await task();
    } catch (error) {
      setMessage((error as Error).message);
    }
    setBusy(false);
  }

  const upload = (file?: File) =>
    file &&
    run(async () => {
      const form = new FormData();
      form.append("file", file);
      const data = await post("/documents", form);
      setMessage(`Uploaded ${data.filename} (${data.page_count} pages)`);
    });

  const ask = () =>
    run(async () => {
      setReply(null);
      setReply(await post(`/chat?question=${encodeURIComponent(question)}`));
    });

  const review = (approve: boolean) =>
    run(async () => {
      const data = await post(`/reports/${reply!.approval_id}/review?approve=${approve}`);
      setReply({ ...reply!, status: data.status });
    });

  return (
    <main>
      <h1>QueryPilot AI</h1>
      <input type="file" accept=".pdf" disabled={busy}
        onChange={(e) => upload(e.target.files?.[0])} />
      <textarea rows={3} value={question} placeholder="Ask a question or request a report"
        onChange={(e) => setQuestion(e.target.value)} />
      <button disabled={busy || !question.trim()} onClick={ask}>Ask</button>
      {busy && <p>Working...</p>}
      {message && <p>{message}</p>}
      {reply && <pre>{reply.answer}</pre>}
      {reply?.status === "pending" && (
        <>
          <button disabled={busy} onClick={() => review(true)}>Approve and save</button>
          <button disabled={busy} onClick={() => review(false)}>Reject</button>
        </>
      )}
      {reply?.status && <p>Report status: {reply.status}</p>}
    </main>
  );
}