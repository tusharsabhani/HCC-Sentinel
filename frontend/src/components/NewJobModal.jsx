import React, { useState } from 'react';
import { X, Upload, FileText, AlertCircle, Loader2, CheckCircle2 } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import axios from 'axios';
import { auth, db, storage } from '../firebase';
import { ref, uploadBytesResumable, getDownloadURL } from 'firebase/storage';
import { collection, addDoc, serverTimestamp } from 'firebase/firestore';

const NewJobModal = ({ isOpen, onClose }) => {
    const [files, setFiles] = useState([]);
    const [uploading, setUploading] = useState(false);
    const [uploadProgress, setUploadProgress] = useState({});
    const [error, setError] = useState('');
    const [success, setSuccess] = useState(false);

    const handleFileChange = (e) => {
        const selectedFiles = Array.from(e.target.files);
        setFiles(prev => [...prev, ...selectedFiles]);
        setError('');
    };

    const removeFile = (index) => {
        setFiles(files.filter((_, i) => i !== index));
    };

    const handleUpload = async () => {
        if (files.length === 0) return;

        setUploading(true);
        setError('');

        try {
            const user = auth.currentUser;
            if (!user) throw new Error("Not authenticated");

            // Serverless Flow: Upload to Storage -> Trigger Cloud Function
            const uploadPromises = files.map(file => {
                const storagePath = `uploads/${user.uid}/${Date.now()}_${file.name}`;
                const storageRef = ref(storage, storagePath);

                return new Promise((resolve, reject) => {
                    const uploadTask = uploadBytesResumable(storageRef, file);

                    uploadTask.on('state_changed',
                        (snapshot) => {
                            const progress = (snapshot.bytesTransferred / snapshot.totalBytes) * 100;
                            setUploadProgress(prev => ({ ...prev, [file.name]: progress }));
                        },
                        (error) => reject(error),
                        async () => {
                            // After upload, create the Firestore document to trigger the function
                            await addDoc(collection(db, "jobs"), {
                                filename: file.name,
                                user_id: user.uid,
                                storage_path: storagePath,
                                status: "IN QUEUE",
                                progress: 0,
                                created_at: serverTimestamp(),
                                updated_at: serverTimestamp()
                            });
                            resolve();
                        }
                    );
                });
            });

            await Promise.all(uploadPromises);
            setSuccess(true);
            setTimeout(() => {
                setFiles([]);
                setUploadProgress({});
                setSuccess(false);
                onClose();
            }, 2000);

        } catch (err) {
            setError('Failed to process files. Check Firebase setup.');
            console.error(err);
        } finally {
            setUploading(false);
        }
    };

    if (!isOpen) return null;

    return (
        <AnimatePresence>
            <div className="fixed inset-0 z-[60] flex items-center justify-center p-4">
                {/* Backdrop */}
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    onClick={onClose}
                    className="absolute inset-0 bg-slate-900/40 backdrop-blur-sm"
                />

                {/* Modal */}
                <motion.div
                    initial={{ scale: 0.9, opacity: 0, y: 20 }}
                    animate={{ scale: 1, opacity: 1, y: 0 }}
                    exit={{ scale: 0.9, opacity: 0, y: 20 }}
                    className="bg-white w-full max-w-xl rounded-[2.5rem] shadow-2xl relative z-10 overflow-hidden"
                >
                    <div className="px-8 py-6 border-b border-slate-100 flex items-center justify-between">
                        <div>
                            <h3 className="text-xl font-bold text-slate-900">New Clinical Analysis</h3>
                            <p className="text-xs text-slate-500">Upload progress notes for processing</p>
                        </div>
                        <button onClick={onClose} className="p-2 hover:bg-slate-100 rounded-full transition-colors">
                            <X size={20} className="text-slate-400" />
                        </button>
                    </div>

                    <div className="p-8">
                        {!success ? (
                            <>
                                <div
                                    className="border-2 border-dashed border-slate-200 rounded-3xl p-10 flex flex-col items-center justify-center group hover:border-medical-400 hover:bg-medical-50/30 transition-all cursor-pointer relative"
                                    onDragOver={(e) => e.preventDefault()}
                                    onDrop={(e) => {
                                        e.preventDefault();
                                        const droppedFiles = Array.from(e.dataTransfer.files);
                                        setFiles(prev => [...prev, ...droppedFiles]);
                                    }}
                                >
                                    <input
                                        type="file"
                                        multiple
                                        onChange={handleFileChange}
                                        className="absolute inset-0 opacity-0 cursor-pointer"
                                    />
                                    <div className="w-16 h-16 bg-medical-50 text-medical-500 rounded-2xl flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
                                        <Upload size={32} />
                                    </div>
                                    <p className="text-slate-900 font-bold text-lg mb-1">Click or drag files here</p>
                                    <p className="text-slate-400 text-sm">Supports PDF, DOCX, and TXT</p>
                                </div>

                                {files.length > 0 && (
                                    <div className="mt-8 space-y-3 max-h-60 overflow-y-auto pr-2 custom-scrollbar">
                                        {files.map((file, i) => (
                                            <div key={i} className="flex items-center justify-between p-4 bg-slate-50 rounded-2xl border border-slate-100">
                                                <div className="flex items-center gap-3">
                                                    <FileText className="text-medical-400" size={20} />
                                                    <div className="flex-grow">
                                                        <p className="text-sm font-bold text-slate-700 truncate max-w-[200px]">{file.name}</p>
                                                        <div className="flex items-center gap-2">
                                                            <div className="flex-grow h-1 bg-slate-200 rounded-full overflow-hidden">
                                                                <div
                                                                    className="h-full bg-medical-500 transition-all duration-300"
                                                                    style={{ width: `${uploadProgress[file.name] || 0}%` }}
                                                                ></div>
                                                            </div>
                                                            <p className="text-[9px] text-slate-400 font-bold">{(file.size / 1024).toFixed(1)} KB</p>
                                                        </div>
                                                    </div>
                                                </div>
                                                <button onClick={() => removeFile(i)} className="p-1.5 hover:bg-rose-100 text-slate-400 hover:text-rose-600 rounded-lg transition-colors">
                                                    <X size={16} />
                                                </button>
                                            </div>
                                        ))}
                                    </div>
                                )}

                                {error && (
                                    <div className="mt-6 flex items-center gap-2 p-4 rounded-2xl bg-rose-50 border border-rose-100 text-rose-600 text-sm font-medium">
                                        <AlertCircle size={18} />
                                        {error}
                                    </div>
                                )}

                                <div className="mt-8 flex gap-4">
                                    <button
                                        onClick={onClose}
                                        className="flex-1 px-6 py-3.5 rounded-2xl border border-slate-200 font-bold text-slate-600 hover:bg-slate-50 transition-all"
                                    >
                                        Cancel
                                    </button>
                                    <button
                                        onClick={handleUpload}
                                        disabled={files.length === 0 || uploading}
                                        className="flex-[2] bg-medical-500 hover:bg-medical-600 text-white font-bold py-3.5 rounded-2xl shadow-lg shadow-medical-500/25 transition-all flex items-center justify-center gap-2 disabled:opacity-50"
                                    >
                                        {uploading ? <Loader2 className="animate-spin" /> : 'Start Analysis'}
                                    </button>
                                </div>
                            </>
                        ) : (
                            <motion.div
                                initial={{ opacity: 0, scale: 0.9 }}
                                animate={{ opacity: 1, scale: 1 }}
                                className="py-12 flex flex-col items-center justify-center"
                            >
                                <div className="w-20 h-20 bg-emerald-100 text-emerald-600 rounded-full flex items-center justify-center mb-6">
                                    <CheckCircle2 size={40} />
                                </div>
                                <h3 className="text-2xl font-black text-slate-900 mb-2">Upload Successful</h3>
                                <p className="text-slate-500 text-center">Your files are being processed in the background. Close this to see progress in the dashboard.</p>
                            </motion.div>
                        )}
                    </div>
                </motion.div>
            </div>
        </AnimatePresence>
    );
};

export default NewJobModal;
