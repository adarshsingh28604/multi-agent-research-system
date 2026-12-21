import { useEffect, useState } from "react";
import Progress from "./components/Progress";
import Result from "./components/Result";

const EXAMPLES = ["Solid-state batteries", "AI in crop disease detection", "Future of WebAssembly"];

export default function App() {
  const [topic, setTopic] = useState("");
  const [data, setData] = useState({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [seconds, setSeconds] = useState(0);

  useEffect(() => {
    if (!loading) return;
    const id = setInterval(() => setSeconds((s) => s + 1), 1000);
    return () => clearInterval(id);
  }, [loading]);

  async function start(e) {
    e.preventDefault();
    setData({});
    setError("");
    setSeconds(0);
    setLoading(true);
    try {
      const res = await fetch("/api/research", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic: topic.trim() }),
      });
      if (res.status === 429) throw new Error("Hourly demo limit reached. Try again later.");
      if (!res.ok) throw new Error(`The server returned ${res.status}. Please try again.`);

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop();
        for (const line of lines) {
          const event = JSON.parse(line);
          if (event.key === "error") setError(event.value);
          else setData((old) => ({ ...old, [event.key]: event.value }));
        }
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <header>
        <div className="wrap">
          <h1>Ask once. Four agents do the research.</h1>
          <p>They search the web, read a source, write a report and then critique it.</p>
          <form onSubmit={start}>
            <input
              aria-label="Research topic"
              placeholder="What should we research?"
              value={topic}
              maxLength={300}
              onChange={(e) => setTopic(e.target.value)}
            />
            <button disabled={loading || !topic.trim()}>
              {loading ? "Researching…" : "Start research"}
            </button>
          </form>
          <div className="examples">
            {EXAMPLES.map((x) => (
              <button key={x} type="button" disabled={loading} onClick={() => setTopic(x)}>{x}</button>
            ))}
          </div>
        </div>
      </header>

      <main className="wrap">
        <Progress data={data} loading={loading} seconds={seconds} />
        <section>
          {error && <p className="error" role="alert">{error}</p>}
          <Result data={data} loading={loading} />
        </section>
      </main>
    </>
  );
}