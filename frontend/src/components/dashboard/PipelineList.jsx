import React from 'react';
import ListPager from './ListPager';

const STATUS_STYLES = {
  Saved: 'bg-amber-500/20 text-amber-300',
  Processing: 'bg-sky-500/20 text-sky-300',
  Ranked: 'bg-green-500/20 text-green-300',
  Failed: 'bg-red-500/20 text-red-300',
};

const PipelineList = ({ items, total, offset = 0, pageSize = 25, loading, onPrev, onNext }) => {
  const rows = items || [];
  const count = total ?? rows.length;

  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
      <div className="mb-4 flex items-center justify-between gap-3">
        <h2 className="text-base font-semibold text-white">Pipeline</h2>
        <span className="text-xs text-gray-400">
          {count > rows.length ? `${rows.length} of ${count}` : count} applicants
        </span>
      </div>

      {loading ? (
        <p className="text-sm text-gray-400">Loading applications...</p>
      ) : rows.length === 0 ? (
        <p className="text-sm text-gray-400">
          {count > 0 ? 'No applications on this page.' : 'No applications for this job yet.'}
        </p>
      ) : (
        <div className="pipeline-list-scroll space-y-3">
          {rows.map((item) => {
            const title = item.name || item.subject || 'Application';
            const detail = item.name ? item.subject : item.sender_email;
            return (
              <div
                key={item.application_id}
                className="flex items-start justify-between gap-3 rounded-xl border border-white/10 bg-black/20 px-4 py-3"
              >
                <div className="min-w-0">
                  <p className="truncate text-sm font-medium text-white">{title}</p>
                  {detail && (
                    <p className="mt-1 truncate text-xs text-gray-400">{detail}</p>
                  )}
                  {item.pipeline_status === 'Ranked' && item.score != null && (
                    <p className="mt-1 text-xs text-gray-300">Score {item.score}</p>
                  )}
                </div>
                <span
                  className={`shrink-0 rounded-lg px-3 py-1 text-xs font-medium ${
                    STATUS_STYLES[item.pipeline_status] || 'bg-white/10 text-gray-300'
                  }`}
                >
                  {item.pipeline_status}
                </span>
              </div>
            );
          })}
        </div>
      )}
      <ListPager
        offset={offset}
        pageSize={pageSize}
        total={count}
        onPrev={onPrev}
        onNext={onNext}
      />
    </div>
  );
};

export default PipelineList;
