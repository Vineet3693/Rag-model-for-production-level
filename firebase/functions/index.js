/**
 * Enterprise RAG System - Firebase Cloud Functions
 * Main entry point for all cloud functions
 */

import { initializeApp } from 'firebase-admin/app';
import { getFirestore, FieldValue } from 'firebase-admin/firestore';
import { getStorage } from 'firebase-admin/storage';
import { onObjectFinalized } from 'firebase-functions/v2/storage';
import { onSchedule } from 'firebase-functions/v2/scheduler';
import { onUserCreated } from 'firebase-functions/v2/identity';
import { logger } from 'firebase-functions/v1';

// Initialize Firebase Admin
initializeApp();
const db = getFirestore();
const bucket = getStorage().bucket();

// Export functions
export { onDocumentUpload } from './src/onDocumentUpload.js';
export { scheduledIngestion } from './src/scheduledIngestion.js';
export { onUserCreate } from './src/onUserCreate.js';
export { cleanupOldData } from './src/cleanupOldData.js';

// Health check endpoint
export const healthCheck = onSchedule(
  { schedule: 'every 5 minutes', timeZone: 'UTC' },
  async (event) => {
    logger.info('Health check running');
    await db.collection('system').doc('health').set({
      lastCheck: FieldValue.serverTimestamp(),
      status: 'healthy'
    }, { merge: true });
  }
);

logger.info('Cloud Functions initialized successfully');
