
import React, { useEffect, useState } from 'react';
import { X, Download } from 'lucide-react';
import {
  getCandidateResume,
  hireCandidate,
  interviewErrorText,
  sendInterviewInvitation,
} from '../../services/dashboard';

const ResumeDrawer = ({ candidate, isOpen, onClose, onInterviewNotice }) => {
  const [showInterviewForm, setShowInterviewForm] = useState(false);
  const [interviewDate, setInterviewDate] = useState('');
  const [interviewTime, setInterviewTime] = useState('');
  const [interviewError, setInterviewError] = useState('');
  const [sendingInvitation, setSendingInvitation] = useState(false);
  const [hired, setHired] = useState(candidate?.status === 'HIRED');
  const [hiring, setHiring] = useState(false);
  const [hireError, setHireError] = useState('');
  const [resumeUrl, setResumeUrl] = useState('');
  const [resumeLoading, setResumeLoading] = useState(false);
  const [resumeError, setResumeError] = useState('');
  const [resumeType, setResumeType] = useState("");

  const candidateId = candidate?.candidate_id ?? candidate?.id;

  useEffect(() => {
    setHired(candidate?.status === 'HIRED');
    setHireError('');
  }, [candidate?.id, candidate?.candidate_id, candidate?.status]);

  useEffect(() => {
    let objectUrl = '';
    let cancelled = false;

    if (!isOpen || !candidateId) {
      setResumeUrl('');
      setResumeLoading(false);
      setResumeError('');
      return undefined;
    }

    setResumeUrl('');
    setResumeLoading(true);
    setResumeError('');

    getCandidateResume(candidateId)
      .then((result) => {
        objectUrl = URL.createObjectURL(result.Blob);
        if (cancelled) {
          URL.revokeObjectURL(objectUrl);
          return;
        }
        setResumeUrl(objectUrl);
        setResumeType(result.type)
      })
      .catch((error) => {
        if (cancelled) return;
        setResumeError(error.response?.data?.detail || 'Could not load the resume.');
      })
      .finally(() => {
        if (cancelled) return;
        setResumeLoading(false);
      });

    return () => {
      cancelled = true;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [candidateId, isOpen]);

  if (!isOpen || !candidate) return null;

  const formatList = (value) => {
    if (!value) return [];
    if (Array.isArray(value)) return value.filter(Boolean);
    return String(value)
      .split(/[,;\n]/)
      .map((item) => item.trim())
      .filter(Boolean);
  };

  const strengths = formatList(candidate.strengths);
  const weaknesses = formatList(candidate.weaknesses);
  const skills = formatList(candidate.skills);

  const renderChips = (items, emptyText, tone) => (
    items.length > 0 ? (
      <ul className="profile-chip-row">
        {items.map((item, index) => (
          <li key={`${item}-${index}`} className={`profile-chip ${tone}`}>
            {item}
          </li>
        ))}
      </ul>
    ) : (
      <p className="text-sm text-gray-500">{emptyText}</p>
    )
  );

  const openInterviewForm = () => {
    setInterviewDate('');
    setInterviewTime('');
    setInterviewError('');
    setShowInterviewForm(true);
  };

  const closeInterviewForm = () => {
    if (!sendingInvitation) setShowInterviewForm(false);
  };

  const handleInterviewSubmit = async (event) => {
    event.preventDefault();
    if (!interviewDate || !interviewTime) {
      setInterviewError('Choose an interview date and time.');
      return;
    }

    const name = candidate?.name || 'the applicant';
    setSendingInvitation(true);
    setInterviewError('');
    try {
      await sendInterviewInvitation({
        candidateId,
        interviewDate,
        interviewTime,
      });
      setShowInterviewForm(false);
      onInterviewNotice?.({ ok: true, text: `Interview email sent to ${name}.` });
    } catch (error) {
      const message = interviewErrorText(error);
      setInterviewError(message);
      onInterviewNotice?.({ ok: false, text: `Interview email could not be sent to ${name}. ${message}` });
    } finally {
      setSendingInvitation(false);
    }
  };

  const handleHire = async () => {
    setHiring(true);
    setHireError('');
    try {
      await hireCandidate(candidateId);
      setHired(true);
    } catch (error) {
      setHireError(error.response?.data?.detail || 'Could not hire this candidate.');
    } finally {
      setHiring(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex justify-end">
      <div
        className="absolute inset-0 bg-black/60 backdrop-blur-sm"
        onClick={onClose}
      />
      <div className="relative w-full max-w-2xl bg-black/90 backdrop-blur-xl border-l border-red-900/30 overflow-y-auto">
        <div className="p-6">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-bold text-white">{candidate.name}</h2>
            <button
              onClick={onClose}
              className="p-2 bg-white/5 rounded-xl hover:bg-white/10 transition"
            >
              <X size={24} className="text-gray-300" />
            </button>
          </div>

          <div className="space-y-6">
            <div>
              <p className="text-sm text-gray-400">Email</p>
              <p className="text-white">{candidate.email}</p>
            </div>

            <div>
              <p className="text-sm text-gray-400">Phone</p>
              <p className="text-white">{candidate.phone || 'Not recorded'}</p>
            </div>

            <div>
              <h3 className="profile-section-title">Skills</h3>
              {renderChips(skills, 'No skills were recorded for this profile.', 'skill')}
            </div>

            <div>
              <p className="text-sm text-gray-400">AI Score</p>
              <div className="flex items-center gap-3">
                <span
                  className={`px-4 py-1 rounded-xl text-lg font-bold ${candidate.score >= 80
                      ? 'bg-green-500/20 text-green-400'
                      : candidate.score >= 60
                        ? 'bg-yellow-500/20 text-yellow-400'
                        : 'bg-red-500/20 text-red-400'
                    }`}
                >
                  {candidate.score}%
                </span>
                <div className="flex-1 h-2 bg-gray-700 rounded-full overflow-hidden">
                  <div
                    className={`h-full ${candidate.score >= 80
                        ? 'bg-gradient-to-r from-green-500 to-green-700'
                        : candidate.score >= 60
                          ? 'bg-gradient-to-r from-yellow-500 to-yellow-700'
                          : 'bg-gradient-to-r from-red-500 to-red-700'
                      }`}
                    style={{ width: `${candidate.score}%` }}
                  />
                </div>
              </div>
            </div>

            <div className="profile-text-block">
              <h3 className="profile-section-title">Reason</h3>
              <p>{candidate.reason || 'No reason was recorded for this profile.'}</p>
            </div>

            <div>
              <h3 className="profile-section-title">Strengths</h3>
              {renderChips(strengths, 'No strengths were recorded for this profile.', 'strength')}
            </div>

            <div>
              <h3 className="profile-section-title">Weaknesses</h3>
              {renderChips(weaknesses, 'No weaknesses were recorded for this profile.', 'weakness')}
            </div>

            <div className="profile-text-block">
              <h3 className="profile-section-title">Experience</h3>
              <p>{candidate.experience || 'No experience was recorded for this profile.'}</p>
            </div>


            <div className="bg-black/40 border border-red-900/30 rounded-2xl p-6">
              <div className="flex justify-between items-center mb-4">
                <h3 className="profile-section-title cv-heading">CV preview</h3>
                <a
                  href={resumeUrl || undefined}
                  download={`resume-${candidateId}`}
                  aria-disabled={!resumeUrl}
                  className={`flex items-center gap-2 px-4 py-2 bg-white/5 border border-red-900/30 rounded-xl text-sm font-medium text-gray-300 transition ${resumeUrl ? 'hover:bg-white/10' : 'cursor-not-allowed opacity-50'}`}
                >
                  <Download size={18} />
                  Download Resume
                </a>
              </div>
              {resumeLoading && <div className="py-8 text-center text-gray-500">Loading resume...</div>}
              {!resumeLoading && resumeError && (
                <div className="py-8 text-center text-red-400">{resumeError}</div>
              )}
              {!resumeLoading && !resumeError && (
                resumeType === ".pdf" ? (
                  <iframe
                    src={resumeUrl}
                    title={`${candidate.name}'s resume`}
                    className="h-[32rem] w-full rounded-xl border border-white/10 bg-white"
                  />
                ) : (
                  <div className="flex h-[32rem] items-center justify-center rounded-xl border border-white/10 bg-black/20">
                    <div className="text-center">
                      <h3 className="text-xl font-semibold text-white">
                        Preview not available
                      </h3>

                      <p className="mt-2 text-gray-400">
                        This resume is a Word document and cannot be previewed.
                      </p>

                      <p className="mt-1 text-gray-400">
                        Click <strong>Download Resume</strong> to view it.
                      </p>
                    </div>
                  </div>
                )
              )}
            </div>

            <div className="flex gap-3 pt-4 border-t border-red-900/30">
              <button
                onClick={openInterviewForm}
                className="flex-1 px-4 py-3 bg-blue-600 rounded-xl text-sm font-medium text-white hover:bg-blue-700 transition"
              >
                Call for Interview
              </button>
              <button
                onClick={handleHire}
                disabled={hired || hiring}
                className="flex-1 px-4 py-3 bg-green-600 rounded-xl text-sm font-medium text-white hover:bg-green-700 transition disabled:cursor-not-allowed disabled:opacity-60"
              >
                {hired ? 'Hired' : hiring ? 'Hiring...' : 'Hire'}
              </button>
              <button
                onClick={onClose}
                className="flex-1 px-4 py-3 bg-red-600/20 border border-red-500/30 rounded-xl text-sm font-medium text-red-400 hover:bg-red-600/30 transition"
              >
                Close Profile
              </button>
            </div>
            {hireError && <p className="mt-2 text-sm text-red-400">{hireError}</p>}
          </div>
        </div>
      </div>

      {showInterviewForm && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center bg-black/70 p-4">
          <form
            onSubmit={handleInterviewSubmit}
            className="w-full max-w-md rounded-2xl border border-red-900/40 bg-[#161112] p-6 shadow-2xl"
          >
            <div className="mb-5 flex items-start justify-between gap-4">
              <div>
                <h3 className="text-xl font-semibold text-white">Schedule interview</h3>
                <p className="mt-1 text-sm text-gray-400">Invitation for {candidate.name}</p>
              </div>
              <button
                type="button"
                onClick={closeInterviewForm}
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
                onClick={closeInterviewForm}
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

export default ResumeDrawer;
