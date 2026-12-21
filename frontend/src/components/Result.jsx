import { useState } from "react";
import Markdown from "react-markdown";

const TABS = [
  ["report", "Report"],
  ["feedback", "Critic’s review"],
  ["search_result", "Sources"],
  ["scraped_content", "Scraped text"],
];

export default function Result({ data, loading }) {
  const [picked, setPicked] = useState("report");
  const ready = TABS.filter(([key]) => data[key]);

  if (!ready.length) {
    return (
      <div className="sheet empty">
        <h2>{loading ? "The agents are on it" : "Your report will appear here"}</h2>
        <p>{loading ? "The first results show up as soon as the search finishes." : "Type a topic above or pick an example."}</p>
      </div>
    );
  }

  const active = data[picked] ? picked : data.report ? "report" : ready.at(-1)[0];
  const text = data[active];

  function download() {
    const url = URL.createObjectURL(new Blob([text], { type: "text/markdown" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = `${active}.md`;
    link.click();
    URL.revokeObjectURL(url);
  }

  return (
    <>
      <nav className="tabs">
        {ready.map(([key, label]) => (
          <button key={key} className={key === active ? "on" : ""} onClick={() => setPicked(key)}>{label}</button>
        ))}
      </nav>
      <article className={`sheet ${active === "feedback" ? "critic" : ""}`}>
        <div className="actions">
          <button onClick={() => navigator.clipboard.writeText(text)}>Copy</button>
          <button onClick={download}>Download</button>
        </div>
        <Markdown>{text}</Markdown>
      </article>
    </>
  );
}