/**
 * Cloud Function: Triggered when a new user is created in Firebase Auth
 * Sets up initial user profile and default settings
 */

import { onUserCreated } from 'firebase-functions/v2/identity';
import { getFirestore } from 'firebase-admin/firestore';
import { logger } from 'firebase-functions/v1';

const db = getFirestore();

export const onUserCreate = onUserCreated(async (event) => {
  const user = event.data;
  
  if (!user.uid) {
    logger.warn('User created without UID');
    return;
  }

  try {
    logger.info(`Setting up profile for new user: ${user.uid}`);
    
    const userProfile = {
      uid: user.uid,
      email: user.email || null,
      displayName: user.displayName || null,
      photoURL: user.photoURL || null,
      createdAt: new Date().toISOString(),
      role: 'user', // Default role
      settings: {
        notifications: true,
        theme: 'light',
        language: 'en'
      },
      usage: {
        queryCount: 0,
        documentCount: 0,
        lastActiveAt: null
      }
    };
    
    // Create user profile document
    await db.collection('users').doc(user.uid).set(userProfile);
    
    // Create user's query history subcollection reference
    await db.collection('query_history').doc(user.uid).set({
      createdAt: new Date().toISOString()
    });
    
    logger.info(`User profile created successfully: ${user.uid}`);
    
    return { success: true, uid: user.uid };
    
  } catch (error) {
    logger.error(`Error creating user profile: ${error.message}`);
    throw error;
  }
});
