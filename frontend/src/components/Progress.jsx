const STEPS = [
  ["search_result", "Search agent", "Finds recent sources"],
  ["scraped_content", "Reader agent", "Scrapes the best page"],
  ["report", "Writer", "Drafts the report"],
  ["feedback", "Critic", "Reviews the draft"],
];

export default function Progress({ data, loading, seconds }) {
  const current = STEPS.findIndex(([key]) => !(key in data));

  return (
    <aside>
      <ol className="steps">
        {STEPS.map(([key, name, job], i) => {
          const status = key in data ? "done" : loading && i === current ? "active" : "";
          return (
            <li key={key} className={status}>
              <span className="dot">{status === "done" ? "✓" : i + 1}</span>
              <div><strong>{name}</strong><small>{status === "active" ? "Working…" : job}</small></div>
            </li>
          );
        })}
      </ol>
      {seconds > 0 && <p className="time">{loading ? "Running" : "Finished"}: {seconds}s</p>}
    </aside>
  );
}