import React, { useCallback, useEffect, useState, Suspense, lazy } from "react";
import UrlForm from "./components/UrlForm";
import SectionHeader from "./components/ui/SectionHeader";
const UrlTable = lazy(() => import("./components/UrlTable"));
const StatsChart = lazy(() => import("./components/StatsChart"));
import { getUrls } from "./api";
import { UrlData } from "./types";

function App() {
  const [urls, setUrls] = useState<UrlData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadUrls = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      const data = await getUrls();
      setUrls(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load URLs");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadUrls();
  }, [loadUrls]);

  return (
    <div className="app-shell">
      <header className="page-header">Easy URL Shortener</header>

      <section className="hero-section">
        <div className="hero-card hero-card--compact">
          <div className="hero-copy hero-copy--centered">
            <span className="eyebrow">Simplify your URL</span>
            <h1>Shorten your link in one step.</h1>
            <p className="hero-helper">Enter your URL below and click Shorten.</p>
            <UrlForm onShortened={loadUrls} />
          </div>
        </div>
      </section>

      <section className="panel panel-table">
        <SectionHeader
          title="Recent URLs"
          description="Track each shortened link, copy with one click, and inspect daily click analytics."
        />
        {error && <div className="error-message">{error}</div>}
        <Suspense fallback={<div className="empty-state">Loading table...</div>}>
          <UrlTable urls={urls} loading={loading} />
        </Suspense>
      </section>

      <section className="panel panel-chart">
        <SectionHeader
          title="Statistics"
          description="Review recent clicks and performance for your shortened links."
        />
        <Suspense fallback={<div className="empty-state">Loading chart...</div>}>
          <StatsChart urls={urls} loading={loading} />
        </Suspense>
      </section>
    </div>
  );
}

export default App;
