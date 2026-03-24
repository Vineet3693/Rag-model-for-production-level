# Firebase Configuration Guide

## Overview
This guide walks you through setting up Firebase for the Enterprise RAG System.

## Prerequisites
- Google Cloud account
- Firebase project created

## Step 1: Create Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Click "Add project"
3. Enter project name: `enterprise-rag-system`
4. Enable/disable Google Analytics (optional)
5. Click "Create project"

## Step 2: Enable Authentication

1. Navigate to **Authentication** → **Sign-in method**
2. Enable these providers:
   - **Email/Password**: For direct authentication
   - **Google**: For OAuth sign-in
   
### Configure Email/Password
- Toggle "Enable"
- Save

### Configure Google Sign-In
- Toggle "Enable"
- Add your support email
- Save

## Step 3: Create Firestore Database

1. Navigate to **Firestore Database**
2. Click "Create database"
3. Choose **Production mode**
4. Select your region (closest to your users)
5. Click "Enable"

### Security Rules
Update Firestore rules in `firebase/firestore.rules`:

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // Users can read/write their own data
    match /users/{userId}/{document=**} {
      allow read, write: if request.auth != null && request.auth.uid == userId;
    }
    
    // Query history - user specific
    match /query_history/{userId}/{queryId} {
      allow read, write: if request.auth.uid == userId;
    }
    
    // Documents - authenticated users can read, owners can write
    match /documents/{docId} {
      allow read: if request.auth != null;
      allow write: if request.auth != null && resource.data.ownerId == request.auth.uid;
    }
    
    // Feedback - authenticated users can submit
    match /feedback/{feedbackId} {
      allow create: if request.auth != null;
      allow read: if request.auth != null;
    }
    
    // Analytics - admin only (custom claim required)
    match /analytics/{docId} {
      allow read: if request.auth != null && get(/databases/$(database)/documents/users/$(request.auth.uid)).data.role == 'admin';
    }
  }
}
```

Deploy rules:
```bash
firebase deploy --only firestore:rules
```

## Step 4: Create Storage Bucket

1. Navigate to **Storage**
2. Click "Get started"
3. Choose **Production mode**
4. Select region (same as Firestore)
5. Click "Done"

### Storage Rules
Update rules in `firebase/storage.rules`:

```javascript
rules_version = '2';
service firebase.storage {
  match /b/{bucket}/o {
    // User documents folder
    match /documents/{userId}/{fileName} {
      allow read: if request.auth != null;
      allow write: if request.auth != null 
                   && request.auth.uid == userId
                   && request.resource.size < 50 * 1024 * 1024  // 50MB limit
                   && ['application/pdf', 'application/msword', 
                       'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                       'text/plain', 'text/csv'].indexOf(request.resource.contentType) > -1;
    }
    
    // Public assets
    match /assets/{allPaths=**} {
      allow read: if true;
    }
  }
}
```

Deploy rules:
```bash
firebase deploy --only storage:rules
```

## Step 5: Get Service Account Credentials

1. Go to **Project Settings** (gear icon)
2. Navigate to **Service accounts** tab
3. Click "Generate new private key"
4. Save the JSON file securely
5. Copy credentials to your environment variables

### Environment Variables
Add to `.env.local`:

```bash
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
FIREBASE_CLIENT_EMAIL=firebase-adminsdk-xxxxx@your-project.iam.gserviceaccount.com
FIREBASE_STORAGE_BUCKET=your-project.appspot.com
FIREBASE_DATABASE_URL=https://your-project.firebaseio.com
```

## Step 6: Configure Web App

1. Go to **Project Settings** → **General**
2. Scroll to "Your apps" section
3. Click web icon (</>) to add web app
4. Register app with nickname: "Enterprise RAG Frontend"
5. Copy the configuration object

### Update Frontend Config
Edit `frontend/src/firebase/config.js`:

```javascript
const firebaseConfig = {
  apiKey: "AIzaSy...",
  authDomain: "your-project.firebaseapp.com",
  projectId: "your-project-id",
  storageBucket: "your-project.appspot.com",
  messagingSenderId: "123456789",
  appId: "1:123456789:web:abcdef123456"
};
```

## Step 7: Create Firestore Indexes

Composite indexes are required for certain queries. Deploy indexes:

```bash
firebase deploy --only firestore:indexes
```

Indexes defined in `firebase/firestore.indexes.json`:

```json
{
  "indexes": [
    {
      "collectionGroup": "query_history",
      "queryScope": "COLLECTION",
      "fields": [
        {"fieldPath": "userId", "order": "ASCENDING"},
        {"fieldPath": "timestamp", "order": "DESCENDING"}
      ]
    },
    {
      "collectionGroup": "documents",
      "queryScope": "COLLECTION",
      "fields": [
        {"fieldPath": "ownerId", "order": "ASCENDING"},
        {"fieldPath": "status", "order": "ASCENDING"},
        {"fieldPath": "createdAt", "order": "DESCENDING"}
      ]
    }
  ]
}
```

## Step 8: Deploy Cloud Functions

Cloud Functions automate backend processes:

```bash
cd firebase/functions
npm install
firebase deploy --only functions
```

### Available Functions:
- `onDocumentUpload`: Triggered when new document uploaded
- `scheduledIngestion`: Daily ingestion job
- `onUserCreate`: Setup new user data
- `cleanupOldData`: Scheduled cleanup of old data

## Step 9: Test Authentication

Test the setup:

```bash
# Start Firebase emulators
firebase emulators:start

# In another terminal, test auth
curl -X POST http://localhost:4000/identitytoolkit.googleapis.com/v1/accounts:signUp?key=YOUR_API_KEY \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123","returnSecureToken":true}'
```

## Step 10: Monitoring & Usage

### View Usage Dashboard
- Navigate to **Usage** in Firebase Console
- Monitor reads, writes, storage, bandwidth

### Set Up Budget Alerts
1. Go to **Project Settings** → **Usage and billing**
2. Set budget amount
3. Configure email alerts

## Troubleshooting

### Common Issues

**Authentication fails:**
- Verify API key is correct
- Check authorized domains in Firebase Console
- Ensure CORS is properly configured

**Firestore permission denied:**
- Review security rules
- Check user authentication status
- Verify user ID matches rules

**Storage upload fails:**
- Check file size limits
- Verify content-type is allowed
- Review storage rules

## Cost Optimization

1. **Set up quotas** to prevent unexpected charges
2. **Use caching** (Redis) to reduce Firestore reads
3. **Implement pagination** for large collections
4. **Schedule cleanup** of old data
5. **Monitor usage** regularly

## Next Steps

- Configure Firebase Analytics for user behavior tracking
- Set up Firebase Cloud Messaging for notifications
- Implement Firebase Remote Config for feature flags
- Connect to BigQuery for advanced analytics

For more information:
- [Firebase Documentation](https://firebase.google.com/docs)
- [Firestore Data Modeling](https://firebase.google.com/docs/firestore/manage-data/structure-data)
- [Firebase Security Rules](https://firebase.google.com/docs/rules)
