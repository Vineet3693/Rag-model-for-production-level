import { 
  collection, 
  doc, 
  addDoc, 
  getDoc, 
  getDocs, 
  query, 
  where, 
  orderBy, 
  limit,
  updateDoc,
  deleteDoc,
  serverTimestamp 
} from 'firebase/firestore';
import { db } from './config';

const QUERIES_COLLECTION = 'queries';
const DOCUMENTS_COLLECTION = 'documents';
const FEEDBACK_COLLECTION = 'feedback';

export const saveQuery = async (userId, queryData) => {
  const queriesRef = collection(db, QUERIES_COLLECTION);
  return await addDoc(queriesRef, {
    userId,
    ...queryData,
    createdAt: serverTimestamp()
  });
};

export const getUserQueries = async (userId, pageLimit = 50) => {
  const queriesRef = collection(db, QUERIES_COLLECTION);
  const q = query(
    queriesRef,
    where('userId', '==', userId),
    orderBy('createdAt', 'desc'),
    limit(pageLimit)
  );
  const snapshot = await getDocs(q);
  return snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() }));
};

export const saveDocument = async (userId, docData) => {
  const docsRef = collection(db, DOCUMENTS_COLLECTION);
  return await addDoc(docsRef, {
    userId,
    ...docData,
    createdAt: serverTimestamp()
  });
};

export const getUserDocuments = async (userId) => {
  const docsRef = collection(db, DOCUMENTS_COLLECTION);
  const q = query(docsRef, where('userId', '==', userId));
  const snapshot = await getDocs(q);
  return snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() }));
};

export const saveFeedback = async (queryId, feedback) => {
  const feedbackRef = collection(db, FEEDBACK_COLLECTION);
  return await addDoc(feedbackRef, {
    queryId,
    ...feedback,
    createdAt: serverTimestamp()
  });
};

export const getDocument = async (docId) => {
  const docRef = doc(db, DOCUMENTS_COLLECTION, docId);
  const docSnap = await getDoc(docRef);
  return docSnap.exists() ? { id: docSnap.id, ...docSnap.data() } : null;
};

export const deleteDocument = async (docId) => {
  const docRef = doc(db, DOCUMENTS_COLLECTION, docId);
  await deleteDoc(docRef);
};
