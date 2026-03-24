/**
 * Cloud Function: Scheduled ingestion job
 * Runs periodically to process pending documents in the queue
 */

import { onSchedule } from 'firebase-functions/v2/scheduler';
import { getFirestore, FieldValue, runTransaction } from 'firebase-admin/firestore';
import { logger } from 'firebase-functions/v1';

const db = getFirestore();

export const scheduledIngestion = onSchedule(
  { schedule: 'every 1 minutes', timeZone: 'UTC', retryCount: 3 },
  async (event) => {
    logger.info('Starting scheduled ingestion job');
    
    try {
      // Get pending items from processing queue (limit to batch size)
      const queueSnapshot = await db.collection('processing_queue')
        .where('status', '==', 'pending')
        .orderBy('createdAt', 'asc')
        .limit(10)
        .get();
      
      if (queueSnapshot.empty) {
        logger.info('No pending items in queue');
        return { processed: 0 };
      }
      
      let processedCount = 0;
      const batch = db.batch();
      
      for (const doc of queueSnapshot.docs) {
        const item = doc.data();
        logger.info(`Processing queue item: ${doc.id} for document ${item.documentId}`);
        
        // Update status to processing
        batch.update(doc.ref, { 
          status: 'processing',
          startedAt: FieldValue.serverTimestamp()
        });
        
        // In a real implementation, you would:
        // 1. Fetch the document from Storage
        // 2. Extract text content
        // 3. Chunk the text
        // 4. Generate embeddings
        // 5. Store in vector database
        // 6. Update document status
        
        // For now, mark as completed (placeholder)
        const docRef = db.collection('documents').doc(item.documentId);
        batch.update(docRef, {
          status: 'processed',
          processedAt: FieldValue.serverTimestamp()
        });
        
        // Mark queue item as complete
        batch.update(doc.ref, {
          status: 'completed',
          completedAt: FieldValue.serverTimestamp()
        });
        
        processedCount++;
      }
      
      await batch.commit();
      
      logger.info(`Scheduled ingestion completed: ${processedCount} items processed`);
      return { processed: processedCount };
      
    } catch (error) {
      logger.error(`Error in scheduled ingestion: ${error.message}`);
      throw error;
    }
  }
);
