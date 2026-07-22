
import React, { useState } from 'react';
import { Trophy } from 'lucide-react';
import { hireCandidate } from '../../services/dashboard';

const formatTags = (value) => {
  if (!value) return [];
  if (Array.isArray(value)) return value.filter(Boolean);
  return String(value)
    .split(/[,;\n]/)
    .map((item) => item.trim())
    .filter(Boolean);
};

const CandidateCard = ({ candidate, isTop, onViewResume, onInterview, onReject }) => {
  const [hired, setHired] = useState(candidate.status === 'HIRED');
  const [hiring, setHiring] = useState(false);
  const [hireError, setHireError] = useState('');
  const strengths = formatTags(candidate.strengths).slice(0, 3);
  const weaknesses = formatTags(candidate.weaknesses).slice(0, 2);

  const handleHire = async () => {
    setHiring(true);
    setHireError('');
    try {
      await hireCandidate(candidate.candidate_id ?? candidate.id);
      setHired(true);
    } catch (error) {
      setHireError(error.response?.data?.detail || 'Could not hire this candidate.');
    } finally {
      setHiring(false);
    }
  };

  return (
    <div className="bg-black/30 backdrop-blur-md border border-red-900/30 rounded-2xl p-5 hover:border-red-700/40 transition-all">
      <div className="flex justify-between items-start mb-3">
        <div className="flex items-center gap-2">
          <h3 className="text-lg font-semibold text-white">{candidate.name}</h3>
          {isTop && (
            <div className="flex items-center gap-1 px-2 py-0.5 bg-yellow-500/20 text-yellow-400 rounded-lg text-xs font-semibold">
              <Trophy size={14} />
              Best Match
            </div>
          )}
        </div>
        <span
          className={`px-3 py-1 rounded-lg text-sm font-bold ${candidate.score >= 80
            ? 'bg-green-500/20 text-green-400'
            : candidate.score >= 60
              ? 'bg-yellow-500/20 text-yellow-400'
              : 'bg-red-500/20 text-red-400'
            }`}
        >
          {candidate.score}%
        </span>
      </div>

      <p className="text-sm text-gray-400 mb-2">{candidate.email}</p>
      <div className="mb-4">
        <div className="h-2 bg-gray-700 rounded-full overflow-hidden">
          <div
            className={`h-full transition-all duration-1000 ${candidate.score >= 80
              ? 'bg-gradient-to-r from-green-500 to-green-700'
              : candidate.score >= 60
                ? 'bg-gradient-to-r from-yellow-500 to-yellow-700'
                : 'bg-gradient-to-r from-red-500 to-red-700'
              }`}
            style={{ width: `${candidate.score}%` }}
          />
        </div>
      </div>

      <p className="text-sm text-gray-300 mb-3">{candidate.reason}</p>

      <div className="flex flex-wrap gap-2 mb-4">
        {strengths.map((strength, idx) => (
          <span
            key={idx}
            className="px-2 py-1 bg-green-500/10 text-green-400 rounded-lg text-xs"
          >
            {strength}
          </span>
        ))}
        {weaknesses.map((weakness, idx) => (
          <span
            key={idx}
            className="px-2 py-1 bg-red-500/10 text-red-400 rounded-lg text-xs"
          >
            {weakness}
          </span>
        ))}
      </div>

      <div className="flex gap-2">
        <button
          onClick={onViewResume}
          className="flex-1 px-3 py-2 bg-white/5 border border-red-900/30 rounded-xl text-sm font-medium text-gray-300 hover:bg-white/10 transition"
        >
          View Resume
        </button>
        <button
          onClick={onInterview}
          className="flex-1 px-3 py-2 bg-blue-600 rounded-xl text-sm font-medium text-white hover:bg-blue-700 transition"
        >
          Call for Interview
        </button>
        <button
          onClick={handleHire}
          disabled={hired || hiring}
          className="flex-1 px-3 py-2 bg-green-600 rounded-xl text-sm font-medium text-white hover:bg-green-700 transition disabled:cursor-not-allowed disabled:opacity-60"
        >
          {hired ? 'Hired' : hiring ? 'Hiring...' : 'Hire'}
        </button>
      </div>
      {hireError && <p className="mt-2 text-sm text-red-400">{hireError}</p>}
    </div>
  );
};

export default CandidateCard;
