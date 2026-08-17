import { useEffect, useState } from "react";
import { AlertRule, api } from "../../api/client";

export function AlertsPage() {
  const [rules, setRules] = useState<AlertRule[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .listAlertRules()
      .then((res) => setRules(res.items))
      .catch((e: Error) => setError(e.message));
  }, []);

  if (error) return <p className="error">{error}</p>;

  return (
    <section>
      <h2>Alert Rules</h2>
      {rules.length === 0 ? (
        <p className="muted">No watch rules configured.</p>
      ) : (
        rules.map((r) => (
          <article key={r.id} className="card">
            <strong>{r.name}</strong>
            <p className="muted">
              Min confidence {(r.min_confidence * 100).toFixed(0)}% ·{" "}
              {r.channels.join(", ")}
            </p>
          </article>
        ))
      )}
    </section>
  );
}
