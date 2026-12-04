
import React, { useState } from 'react';
import SearchBar from './SearchBar';
import CandidateCard from './CandidateCard';
import LoadingSkeleton from './LoadingSkeleton';
import { interviewErrorText, sendInterviewInvitation } from '../../services/dashboard';
import ListPager from './ListPager';

const CandidateRanking = ({
  candidates,
  total,
  offset = 0,
  pageSize = 25,
  selectedJob,
  onViewResume,
  loading,
  onPrev,
  onNext,
  onInterviewNotice,
}) => {
  const [search, setSearch] = useState('');
  const [sort, setSort] = useState('SCORE');
  const [interviewCandidate, setInterviewCandidate] = useState(null);
  const [interviewDate, setInterviewDate] = useState('');
  const [interviewTime, setInterviewTime] = useState('');
  const [interviewError, setInterviewError] = useState('');
  const [sendingInvitation, setSendingInvitation] = useState(false);

  const sortedCandidates = [...(candidates || [])].sort((a, b) => {
    if (sort === 'SCORE') return (b.score || 0) - (a.score || 0);
    return 0;
  });
  const filteredCandidates = sortedCandidates.filter((candidate) => {
    const haystack = `${candidate.name || ''} ${candidate.email || ''} ${candidate.score || ''}`.toLowerCase();
    return haystack.includes(search.toLowerCase());
  });

  const openInterviewDialog = (candidate) => {
    setInterviewCandidate(candidate);
    setInterviewDate('');
    setInterviewTime('');
    setInterviewError('');
  };

  const closeInterviewDialog = () => {
    if (!sendingInvitation) setInterviewCandidate(null);
  };

  const handleInterviewSubmit = async (event) => {
    event.preventDefault();
    if (!interviewDate || !interviewTime) {
      setInterviewError('Choose an interview date and time.');
      return;
    }

    const name = interviewCandidate.name || 'the applicant';
    setSendingInvitation(true);
    setInterviewError('');
    try {
      await sendInterviewInvitation({
        candidateId: interviewCandidate.candidate_id ?? interviewCandidate.id,
        interviewDate,
        interviewTime,
      });
      setInterviewCandidate(null);
      onInterviewNotice?.({ ok: true, text: `Interview email sent to ${name}.` });
    } catch (error) {
      const message = interviewErrorText(error);
      setInterviewError(message);
      onInterviewNotice?.({ ok: false, text: `Interview email could not be sent to ${name}. ${message}` });
    } finally {
      setSendingInvitation(false);
    }
  };

  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
      <div className="mb-4 flex items-start justify-between gap-4">
        <div>
          <h2 className="text-base font-semibold text-white">Ranked applicants</h2>
          <p className="mt-1 text-xs text-gray-400">
            {selectedJob ? selectedJob.title : 'Select a role to review scores'}
          </p>
        </div>
      </div>

      <div className="flex flex-col sm:flex-row gap-4 mb-5">
        <SearchBar value={search} onChange={setSearch} placeholder="Search candidates..." />
        <select
          value={sort}
          onChange={(e) => setSort(e.target.value)}
          className="px-4 py-3 bg-black/30 border border-red-900/30 rounded-xl text-white focus:outline-none focus:ring-2 focus:ring-red-500/30"
        >
          <option value="SCORE">Highest Score</option>
          <option value="NEWEST">Newest</option>
          <option value="OLDEST">Oldest</option>
        </select>
      </div>

      {selectedJob ? (
        <div className="card-scroll space-y-4">
          {loading ? (
            Array(2).fill(0).map((_, idx) => <LoadingSkeleton key={idx} type="candidate" />)
          ) : filteredCandidates.length > 0 ? (
            filteredCandidates.map((candidate, idx) => (
              <CandidateCard
                key={candidate.candidate_id || candidate.id || idx}
                candidate={candidate}
                isTop={idx === 0}
                onViewResume={() => onViewResume(candidate)}
                onInterview={() => openInterviewDialog(candidate)}
                onReject={() => { }}
              />
            ))
          ) : (
            <div className="text-center py-10 text-gray-500">No candidates found</div>
          )}
          <ListPager
            offset={offset}
            pageSize={pageSize}
            total={total || 0}
            onPrev={onPrev}
            onNext={onNext}
          />
        </div>
      ) : (
        <div className="text-center py-10 text-gray-500">Select a job to view candidates</div>
      )}

      {interviewCandidate && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
          <form
            onSubmit={handleInterviewSubmit}
            className="w-full max-w-md rounded-2xl border border-red-900/40 bg-[#161112] p-6 shadow-2xl"
          >
            <div className="mb-5 flex items-start justify-between gap-4">
              <div>
                <h3 className="text-xl font-semibold text-white">Schedule interview</h3>
                <p className="mt-1 text-sm text-gray-400">Invitation for {interviewCandidate.name}</p>
              </div>
              <button
                type="button"
                onClick={closeInterviewDialog}
                className="text-2xl leading-none text-gray-400 hover:text-white"
                aria-label="Close interview dialog"
              >
                &times;
              </button>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <label className="text-sm text-gray-300">
                Date
                <input
                  type="date"
                  value={interviewDate}
                  onChange={(event) => setInterviewDate(event.target.value)}
                  className="mt-2 w-full rounded-xl border border-red-900/30 bg-black/30 px-3 py-2 text-white"
                  required
                />
              </label>
              <label className="text-sm text-gray-300">
                Time
                <input
                  type="time"
                  value={interviewTime}
                  onChange={(event) => setInterviewTime(event.target.value)}
                  className="mt-2 w-full rounded-xl border border-red-900/30 bg-black/30 px-3 py-2 text-white"
                  required
                />
              </label>
            </div>

            {interviewError && <p className="mt-4 text-sm text-red-400">{interviewError}</p>}

            <div className="mt-6 flex justify-end gap-3">
              <button
                type="button"
                onClick={closeInterviewDialog}
                className="rounded-xl border border-white/10 px-4 py-2 text-sm text-gray-300 hover:bg-white/10"
                disabled={sendingInvitation}
              >
                Cancel
              </button>
              <button
                type="submit"
                className="rounded-xl bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
                disabled={sendingInvitation}
              >
                {sendingInvitation ? 'Sending...' : 'Send invitation'}
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};

export default CandidateRanking;
