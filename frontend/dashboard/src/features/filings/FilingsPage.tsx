import { useEffect, useState } from "react";
import { api, Filing } from "../../api/client";

export function FilingsPage() {
  const [filings, setFilings] = useState<Filing[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .listFilings()
      .then((res) => setFilings(res.items))
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p className="muted">Loading filings…</p>;
  if (error) return <p className="error">Failed to load filings: {error}</p>;
  if (filings.length === 0) return <p className="muted">No filings yet.</p>;

  return (
    <section>
      <h2>Layoff Filings</h2>
      {filings.map((f) => (
        <article key={f.id} className="card">
          <strong>{f.employer_name}</strong>
          <span className="muted"> — {f.state}</span>
          <p>
            {f.employee_count} employees · confidence {(f.confidence_score * 100).toFixed(0)}%
          </p>
          <p className="muted">Sources: {f.sources.join(", ")}</p>
        </article>
      ))}
    </section>
  );
}
