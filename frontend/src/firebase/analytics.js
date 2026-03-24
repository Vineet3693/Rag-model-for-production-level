import { logEvent } from 'firebase/analytics';
import { analytics } from './config';

export const logQueryEvent = (queryId, queryText, responseTime) => {
  if (!analytics) return;
  logEvent(analytics, 'query_submitted', {
    query_id: queryId,
    query_length: queryText.length,
    response_time_ms: responseTime
  });
};

export const logUploadEvent = (documentType, fileSize) => {
  if (!analytics) return;
  logEvent(analytics, 'document_uploaded', {
    document_type: documentType,
    file_size_bytes: fileSize
  });
};

export const logFeedbackEvent = (feedbackType, queryId) => {
  if (!analytics) return;
  logEvent(analytics, 'feedback_given', {
    feedback_type: feedbackType,
    query_id: queryId
  });
};

export const logLoginEvent = (method) => {
  if (!analytics) return;
  logEvent(analytics, 'login', { method });
};

export const logErrorEvent = (errorType, errorMessage) => {
  if (!analytics) return;
  logEvent(analytics, 'error', {
    error_type: errorType,
    error_message: errorMessage
  });
};
