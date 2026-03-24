import { create } from 'zustand';
import { uploadDocument, deleteFile } from '../firebase/storage';
import { saveDocument, getUserDocuments, deleteDocument } from '../firebase/firestore';
import { logUploadEvent } from '../firebase/analytics';

export const useDocumentsStore = create((set, get) => ({
  documents: [],
  isUploading: false,
  uploadProgress: 0,
  error: null,

  setDocuments: (docs) => set({ documents: docs }),

  fetchDocuments: async (userId) => {
    try {
      const docs = await getUserDocuments(userId);
      set({ documents: docs });
    } catch (error) {
      set({ error: error.message });
    }
  },

  uploadFile: async (file, userId, metadata = {}) => {
    set({ isUploading: true, uploadProgress: 0, error: null });

    try {
      const result = await uploadDocument(file, userId, metadata);
      
      await saveDocument(userId, {
        name: result.name,
        path: result.path,
        size: result.size,
        type: result.type,
        url: result.downloadURL
      });

      logUploadEvent(file.type, file.size);
      
      // Refresh document list
      await get().fetchDocuments(userId);
      
      set({ isUploading: false, uploadProgress: 100 });
      return result;
    } catch (error) {
      set({ isUploading: false, error: error.message });
      throw error;
    }
  },

  removeDocument: async (docId, filePath, userId) => {
    try {
      await deleteFile(filePath);
      await deleteDocument(docId);
      await get().fetchDocuments(userId);
    } catch (error) {
      set({ error: error.message });
      throw error;
    }
  }
}));

export default useDocumentsStore;
