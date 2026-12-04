import React from 'react';

const ListPager = ({ offset = 0, pageSize = 25, total = 0, onPrev, onNext }) => {
  if (!total || (total <= pageSize && offset === 0)) return null;
  const start = offset + 1;
  const end = Math.min(offset + pageSize, total);

  return (
    <div className="list-pager">
      <button type="button" className="text-link" onClick={onPrev} disabled={offset <= 0}>
        Previous
      </button>
      <span>{start}–{end} of {total}</span>
      <button type="button" className="text-link" onClick={onNext} disabled={end >= total}>
        Next
      </button>
    </div>
  );
};

export default ListPager;
