import React, { useState } from 'react';
import { saveFeedback } from '../firebase/firestore';
import { logFeedbackEvent } from '../firebase/analytics';

function FeedbackButton({ queryId }) {
  const [feedback, setFeedback] = useState(null);

  const handleFeedback = async (type) => {
    if (feedback) return; // Already given feedback
    
    try {
      await saveFeedback(queryId, { type });
      setFeedback(type);
      logFeedbackEvent(type, queryId);
    } catch (error) {
      console.error('Error saving feedback:', error);
    }
  };

  return (
    <div className="mt-2 flex gap-2">
      <button
        onClick={() => handleFeedback('positive')}
        disabled={feedback !== null}
        className={`p-1 rounded ${
          feedback === 'positive' 
            ? 'text-green-600 bg-green-100' 
            : 'text-gray-400 hover:text-green-600'
        }`}
        title="Helpful"
      >
        <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
          <path d="M2 10.5a1.5 1.5 0 113 0v6a1.5 1.5 0 01-3 0v-6zM6 10.333v5.43a2 2 0 001.106 1.79l.05.025A4 4 0 008.943 18h5.416a2 2 0 001.962-1.608l1.2-6A2 2 0 0015.56 8H12V4a2 2 0 00-2-2 1 1 0 00-1 1v.667a4 4 0 01-.8 2.4L6.8 7.933a4 4 0 00-.8 2.4z" />
        </svg>
      </button>
      <button
        onClick={() => handleFeedback('negative')}
        disabled={feedback !== null}
        className={`p-1 rounded ${
          feedback === 'negative' 
            ? 'text-red-600 bg-red-100' 
            : 'text-gray-400 hover:text-red-600'
        }`}
        title="Not helpful"
      >
        <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
          <path d="M18 9.5a1.5 1.5 0 11-3 0v-6a1.5 1.5 0 013 0v6zM14 9.667v-5.43a2 2 0 00-1.105-1.79l-.05-.025A4 4 0 0011.055 2H5.64a2 2 0 00-1.962 1.608l-1.2 6A2 2 0 004.44 12H8v4a2 2 0 002 2 1 1 0 001-1v-.667a4 4 0 01.8-2.4l1.4-1.866a4 4 0 00.8-2.4z" />
        </svg>
      </button>
    </div>
  );
}

export default FeedbackButton;
