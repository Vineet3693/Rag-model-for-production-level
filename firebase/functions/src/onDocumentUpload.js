/**
 * Cloud Function: Triggered when a document is uploaded to Firebase Storage
 * Processes the document and adds it to the RAG index
 */

import { onObjectFinalized } from 'firebase-functions/v2/storage';
import { getFirestore, FieldValue } from 'firebase-admin/firestore';
import { logger } from 'firebase-functions/v1';

const db = getFirestore();

export const onDocumentUpload = onObjectFinalized(async (event) => {
  const bucket = event.bucket;
  const name = event.name; // Full path including userId
  
  if (!name || name.endsWith('/')) {
    return;
  }

  try {
    logger.info(`Processing uploaded document: ${name}`);
    
    // Parse path: documents/{userId}/{filename}
    const parts = name.split('/');
    if (parts.length < 3 || parts[0] !== 'documents') {
      logger.warn(`Invalid document path: ${name}`);
      return;
    }
    
    const userId = parts[1];
    const fileName = parts.slice(2).join('/');
    
    // Create document record in Firestore
    const docRef = await db.collection('documents').add({
      userId,
      fileName,
      storagePath: name,
      status: 'processing',
      uploadedAt: FieldValue.serverTimestamp(),
      processedAt: null,
      chunkCount: 0,
      metadata: {
        size: event.size,
        contentType: event.contentType,
        md5Hash: event.md5Hash
      }
    });
    
    logger.info(`Document record created: ${docRef.id}`);
    
    // Trigger background processing via task queue or pub/sub
    // In production, you'd use Cloud Tasks or Pub/Sub for reliable processing
    await db.collection('processing_queue').add({
      documentId: docRef.id,
      action: 'ingest',
      createdAt: FieldValue.serverTimestamp(),
      status: 'pending'
    });
    
    return { success: true, documentId: docRef.id };
  } catch (error) {
    logger.error(`Error processing document upload: ${error.message}`);
    throw error;
  }
});
