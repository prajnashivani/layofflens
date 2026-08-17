import { FormEvent, useState } from "react";
import { api, SearchResult } from "../../api/client";

export function SearchPage() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      const res = await api.search(query);
      setResults(res.results);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Search failed");
    }
  }

  return (
    <section>
      <h2>Search Employers</h2>
      <form onSubmit={handleSubmit}>
        <input
          type="search"
          placeholder="Employer name…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
      </form>
      {error && <p className="error">{error}</p>}
      {results.map((r) => (
        <article key={r.employer_name} className="card">
          <strong>{r.employer_name}</strong>
          <p className="muted">Confidence: {(r.confidence_score * 100).toFixed(0)}%</p>
        </article>
      ))}
    </section>
  );
}
