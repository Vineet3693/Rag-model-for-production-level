import { ref, uploadBytesResumable, getDownloadURL, deleteObject } from 'firebase/storage';
import { storage } from './config';

export const uploadDocument = async (file, userId, metadata = {}) => {
  const storageRef = ref(storage, `documents/${userId}/${Date.now()}_${file.name}`);
  
  return new Promise((resolve, reject) => {
    const uploadTask = uploadBytesResumable(storageRef, file, {
      contentType: file.type,
      customMetadata: metadata
    });

    uploadTask.on(
      'state_changed',
      (snapshot) => {
        const progress = (snapshot.bytesTransferred / snapshot.totalBytes) * 100;
        console.log(`Upload is ${progress}% done`);
      },
      (error) => {
        reject(error);
      },
      async () => {
        const downloadURL = await getDownloadURL(uploadTask.snapshot.ref);
        resolve({
          downloadURL,
          path: uploadTask.snapshot.ref.fullPath,
          name: file.name,
          size: file.size,
          type: file.type
        });
      }
    );
  });
};

export const deleteFile = async (filePath) => {
  const fileRef = ref(storage, filePath);
  await deleteObject(fileRef);
};

export const getFileURL = async (filePath) => {
  const fileRef = ref(storage, filePath);
  return await getDownloadURL(fileRef);
};
