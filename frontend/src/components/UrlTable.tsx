import React, { useCallback, useEffect, useMemo, useState } from "react";
import { UrlData } from "../types";
import { getShortUrl, getUrlAnalytics } from "../api";
import { formatDate } from "../utils";
import Button from "./ui/Button";
import StatusMessage from "./ui/StatusMessage";

const PAGE_SIZE = 7;

interface UrlTableProps {
  urls: UrlData[];
  loading: boolean;
}

interface AnalyticsCache {
  total_clicks: number;
  last_accessed: string | null;
  click_history: { date: string; clicks: number }[];
}

export default function UrlTable({ urls, loading }: UrlTableProps) {
  const [currentPage, setCurrentPage] = useState(1);
  const [loadingId, setLoadingId] = useState<number | null>(null);
  const [copiedId, setCopiedId] = useState<number | null>(null);
  const [expandedId, setExpandedId] = useState<number | null>(null);
  const [analyticsById, setAnalyticsById] = useState<Record<number, AnalyticsCache>>({});
  const [error, setError] = useState<string | null>(null);

  const pageCount = useMemo(() => Math.max(1, Math.ceil(urls.length / PAGE_SIZE)), [urls.length]);
  const start = useMemo(() => (currentPage - 1) * PAGE_SIZE, [currentPage]);
  const pageUrls = useMemo(() => urls.slice(start, start + PAGE_SIZE), [urls, start]);

  useEffect(() => {
    if (currentPage > pageCount) {
      setCurrentPage(pageCount);
    }
  }, [currentPage, pageCount]);

  const formattedDates = useMemo(
    () =>
      urls.reduce<Record<number, string>>((memo, item) => {
        memo[item.id] = formatDate(item.created_at);
        return memo;
      }, {}),
    [urls],
  );

  const handleCopy = useCallback(
    async (shortCode: string, id: number) => {
      try {
        await navigator.clipboard.writeText(getShortUrl(shortCode));
        setCopiedId(id);
        window.setTimeout(() => setCopiedId(null), 2000);
      } catch {
        setError("Copy failed. Please copy the URL manually.");
      }
    },
    [],
  );

  const handleAnalytics = useCallback(
    async (id: number) => {
      if (analyticsById[id]) {
        setExpandedId(expandedId === id ? null : id);
        return;
      }

      setLoadingId(id);
      setError(null);

      try {
        const result = await getUrlAnalytics(id);
        setAnalyticsById((previous) => ({
          ...previous,
          [id]: {
            total_clicks: result.total_clicks,
            last_accessed: result.last_accessed,
            click_history: result.click_history,
          },
        }));
        setExpandedId(id);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unable to load analytics.");
      } finally {
        setLoadingId(null);
      }
    },
    [analyticsById, expandedId],
  );

  if (loading) {
    return (
      <div className="url-table-skeleton">
        {Array.from({ length: 5 }).map((_, index) => (
          <div key={index} className="skeleton-row">
            <span className="skeleton-cell" />
            <span className="skeleton-cell" />
            <span className="skeleton-cell" />
            <span className="skeleton-cell" />
            <span className="skeleton-cell short" />
          </div>
        ))}
      </div>
    );
  }

  if (!urls.length) return <div className="empty-state">No URLs have been shortened yet.</div>;

  return (
    <>
      {error && <StatusMessage type="error">{error}</StatusMessage>}
      <div className="table-wrapper">
        <table className="url-table">
          <thead>
            <tr>
              <th>Original URL</th>
              <th>Short URL</th>
              <th>Created</th>
              <th>Last accessed</th>
              <th>Clicks</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {pageUrls.map((item) => {
              const analytics = analyticsById[item.id];
              return (
                <React.Fragment key={item.id}>
                  <tr>
                  <td className="truncate-cell" title={item.original_url} data-label="Original URL">
                    {item.original_url}
                  </td>
                  <td data-label="Short URL">
                    <a href={getShortUrl(item.short_code)} target="_blank" rel="noopener noreferrer">
                      {getShortUrl(item.short_code)}
                    </a>
                  </td>
                  <td data-label="Created">{formattedDates[item.id]}</td>
                  <td data-label="Last accessed">{item.last_accessed ? formatDate(item.last_accessed) : "Never"}</td>
                  <td data-label="Clicks">{item.clicks}</td>
                  <td className="table-actions" data-label="Actions">
                    <Button type="button" variant="success" className="copy-link-button" onClick={() => handleCopy(item.short_code, item.id)} icon="📋">
                      {copiedId === item.id ? "Copied!" : "Copy link"}
                    </Button>
                    <Button
                      type="button"
                      variant="accent"
                      className="analytics-link-button"
                      onClick={() => handleAnalytics(item.id)}
                      disabled={loadingId === item.id}
                      icon="📈"
                    >
                      {loadingId === item.id
                        ? "Loading..."
                        : analytics
                        ? expandedId === item.id
                          ? "Hide"
                          : "Analytics"
                        : "Analytics"}
                    </Button>
                  </td>
                </tr>
                {expandedId === item.id && analytics && (
                  <tr className="analytics-row" key={`analytics-${item.id}`}>
                    <td colSpan={6}>
                      <div className="analytics-summary">
                        <div>
                          <strong>Total clicks:</strong> {analytics.total_clicks}
                        </div>
                        <div>
                          <strong>Last accessed:</strong>
                          {analytics.last_accessed
                            ? formatDate(analytics.last_accessed)
                            : "Never"}
                        </div>
                      </div>
                      <div className="analytics-list">
                        {analytics.click_history.length ? (
                          analytics.click_history.map((h) => (
                            <div key={h.date}>
                              {h.date}: {h.clicks} click{h.clicks === 1 ? "" : "s"}
                            </div>
                          ))
                        ) : (
                          <div>No click data yet.</div>
                        )}
                      </div>
                    </td>
                  </tr>
                )}
              </React.Fragment>
              );
            })}
          </tbody>
        </table>
      </div>

      {pageCount > 1 && (
        <div className="pagination" role="navigation" aria-label="Pagination">
          {Array.from({ length: pageCount }, (_, index) => (
            <button
              key={index}
              type="button"
              className={currentPage === index + 1 ? "pagination-button active" : "pagination-button"}
              onClick={() => setCurrentPage(index + 1)}
              aria-current={currentPage === index + 1 ? "page" : undefined}
            >
              {index + 1}
            </button>
          ))}
        </div>
      )}
    </>
  );
}
