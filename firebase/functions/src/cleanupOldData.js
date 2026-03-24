/**
 * Cloud Function: Scheduled cleanup job
 * Removes old temporary files and archives outdated data
 */

import { onSchedule } from 'firebase-functions/v2/scheduler';
import { getFirestore, FieldValue, Query } from 'firebase-admin/firestore';
import { getStorage } from 'firebase-admin/storage';
import { logger } from 'firebase-functions/v1';

const db = getFirestore();
const bucket = getStorage().bucket();

// Configuration
const TEMP_FILE_MAX_AGE_DAYS = 7;
const ARCHIVE_AFTER_DAYS = 90;
const DELETE_AFTER_DAYS = 365;

export const cleanupOldData = onSchedule(
  { schedule: 'every 24 hours', timeZone: 'UTC', retryCount: 2 },
  async (event) => {
    logger.info('Starting cleanup job');
    
    const now = new Date();
    const tempThreshold = new Date(now.getTime() - TEMP_FILE_MAX_AGE_DAYS * 24 * 60 * 60 * 1000);
    const archiveThreshold = new Date(now.getTime() - ARCHIVE_AFTER_DAYS * 24 * 60 * 60 * 1000);
    const deleteThreshold = new Date(now.getTime() - DELETE_AFTER_DAYS * 24 * 60 * 60 * 1000);
    
    let cleanedCount = 0;
    
    try {
      // Clean up temp files from storage
      logger.info('Cleaning up temporary files...');
      const [tempFiles] = await bucket.getFiles({ prefix: 'temp/' });
      
      for (const file of tempFiles) {
        const metadata = await file.getMetadata();
        const created = new Date(metadata[0].timeCreated);
        
        if (created < tempThreshold) {
          await file.delete();
          cleanedCount++;
          logger.debug(`Deleted temp file: ${file.name}`);
        }
      }
      
      // Archive old processed documents
      logger.info('Archiving old documents...');
      const oldDocsSnapshot = await db.collection('documents')
        .where('processedAt', '<', admin.firestore.Timestamp.fromDate(archiveThreshold))
        .where('archived', '==', false)
        .limit(100)
        .get();
      
      const batch = db.batch();
      oldDocsSnapshot.forEach(doc => {
        batch.update(doc.ref, { archived: true, archivedAt: FieldValue.serverTimestamp() });
      });
      await batch.commit();
      
      // Delete very old query history (respecting privacy)
      logger.info('Cleaning up old query history...');
      const oldQueriesSnapshot = await db.collectionGroup('queries')
        .where('timestamp', '<', admin.firestore.Timestamp.fromDate(deleteThreshold))
        .limit(500)
        .get();
      
      const deleteBatch = db.batch();
      oldQueriesSnapshot.forEach(doc => {
        deleteBatch.delete(doc.ref);
      });
      await deleteBatch.commit();
      cleanedCount += oldQueriesSnapshot.size;
      
      // Clean up completed processing queue items older than 30 days
      logger.info('Cleaning up processing queue...');
      const oldQueueSnapshot = await db.collection('processing_queue')
        .where('status', '==', 'completed')
        .where('completedAt', '<', admin.firestore.Timestamp.fromDate(tempThreshold))
        .limit(200)
        .get();
      
      const queueBatch = db.batch();
      oldQueueSnapshot.forEach(doc => {
        queueBatch.delete(doc.ref);
      });
      await queueBatch.commit();
      cleanedCount += oldQueueSnapshot.size;
      
      logger.info(`Cleanup completed: ${cleanedCount} items processed`);
      return { success: true, cleanedCount };
      
    } catch (error) {
      logger.error(`Error in cleanup job: ${error.message}`);
      throw error;
    }
  }
);
