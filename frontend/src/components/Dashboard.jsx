import React, { useState, useEffect } from 'react';
import { db, auth } from '../firebase';
import { collection, query, where, onSnapshot, orderBy } from 'firebase/firestore';
import { useAuth } from '../context/AuthContext';
import {
    Plus,
    LogOut,
    FileText,
    CheckCircle2,
    Clock,
    AlertCircle,
    ChevronRight,
    Search,
    Filter,
    Activity
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import NewJobModal from './NewJobModal';
import JobResults from './JobResults';

const Dashboard = () => {
    const { user } = useAuth();
    const [jobs, setJobs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');
    const [isModalOpen, setIsModalOpen] = useState(false);
    const [selectedJob, setSelectedJob] = useState(null);
    const [currentPage, setCurrentPage] = useState(1);
    const [itemsPerPage, setItemsPerPage] = useState(10);

    useEffect(() => {
        if (!user) return;

        const q = query(
            collection(db, "jobs"),
            where("user_id", "==", user.uid)
        );

        const unsubscribe = onSnapshot(q, (snapshot) => {
            const jobsData = snapshot.docs.map(doc => ({
                id: doc.id,
                ...doc.data()
            }));
            setJobs(jobsData);
            setLoading(false);
        }, (error) => {
            console.error("Firestore Sync Error:", error);
            setLoading(false);
        });

        return unsubscribe;
    }, [user]);

    const handleLogout = () => auth.signOut();

    const getStatusColor = (status) => {
        switch (status) {
            case 'COMPLETED': return 'bg-emerald-100 text-emerald-700 border-emerald-200';
            case 'FAILED': return 'bg-rose-100 text-rose-700 border-rose-200';
            case 'IN QUEUE': return 'bg-amber-100 text-amber-700 border-amber-200';
            default: return 'bg-slate-100 text-slate-700 border-slate-200 underline decoration-dotted';
        }
    };

    const getStatusIcon = (status) => {
        switch (status) {
            case 'COMPLETED': return <CheckCircle2 size={14} />;
            case 'FAILED': return <AlertCircle size={14} />;
            case 'IN QUEUE': return <Clock size={14} className="animate-pulse" />;
            default: return <Activity size={14} className="animate-spin" />;
        }
    };

    const sortedJobs = [...jobs].sort((a, b) => {
        const dateA = a.created_at?.toMillis ? a.created_at.toMillis() : (a.created_at || 0);
        const dateB = b.created_at?.toMillis ? b.created_at.toMillis() : (b.created_at || 0);
        return dateB - dateA;
    });

    const filteredJobs = sortedJobs.filter(job =>
        job.filename.toLowerCase().includes(searchTerm.toLowerCase())
    );

    // Pagination Logic
    const totalPages = Math.ceil(filteredJobs.length / itemsPerPage);
    const paginatedJobs = filteredJobs.slice(
        (currentPage - 1) * itemsPerPage,
        currentPage * itemsPerPage
    );

    // Reset to page 1 when search term changes
    useEffect(() => {
        setCurrentPage(1);
    }, [searchTerm, itemsPerPage]);

    return (
        <div className="min-h-screen bg-[#f8fafc] text-slate-900">
            {/* Top Navigation */}
            <nav className="glass sticky top-0 z-50 border-b border-slate-200/50 px-6 py-4 flex items-center justify-between">
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-medical-500 rounded-xl flex items-center justify-center shadow-lg shadow-medical-500/20">
                        <FileText className="text-white w-6 h-6" />
                    </div>
                    <div>
                        <h1 className="font-bold text-xl tracking-tight">Sentinel Dashboard</h1>
                        <p className="text-[10px] text-slate-500 font-medium uppercase tracking-widest">Medical Logic Core</p>
                    </div>
                </div>

                <div className="flex items-center gap-4">
                    <button
                        onClick={() => setIsModalOpen(true)}
                        className="hidden md:flex items-center gap-2 bg-medical-500 hover:bg-medical-600 text-white px-5 py-2.5 rounded-xl font-semibold shadow-lg shadow-medical-500/20 transition-all active:scale-95"
                    >
                        <Plus size={18} />
                        New Analysis
                    </button>

                    <div className="h-8 w-[1px] bg-slate-200 mx-2"></div>

                    <button
                        onClick={handleLogout}
                        className="p-2.5 rounded-xl bg-slate-100 text-slate-600 hover:bg-rose-50 hover:text-rose-600 transition-colors"
                        title="Logout"
                    >
                        <LogOut size={20} />
                    </button>
                </div>
            </nav>

            <main className="max-w-7xl mx-auto px-6 py-10">
                {/* Header Section */}
                <div className="flex flex-col md:flex-row md:items-end justify-between mb-10 gap-6">
                    <div>
                        <h2 className="text-4xl font-extrabold text-slate-900 mb-2">Welcome Back, Tushar</h2>
                        <p className="text-slate-500">Monitor and manage your clinical notes analysis</p>
                    </div>

                    <div className="flex items-center gap-4 w-full md:w-auto">
                        <div className="relative flex-grow md:w-80">
                            <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400" size={18} />
                            <input
                                type="text"
                                placeholder="Search by filename..."
                                className="w-full pl-11 pr-4 py-3 rounded-2xl bg-white border border-slate-100 shadow-sm focus:border-medical-500 outline-none transition-all"
                                value={searchTerm}
                                onChange={(e) => setSearchTerm(e.target.value)}
                            />
                        </div>
                        <button className="p-3 rounded-2xl bg-white border border-slate-100 shadow-sm text-slate-600 hover:border-medical-500 hover:text-medical-500 transition-all">
                            <Filter size={20} />
                        </button>
                    </div>
                </div>

                {/* Stats Section */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
                    {[
                        { label: 'Total Analyzed', value: jobs.length, icon: FileText, color: 'bg-indigo-50 text-indigo-600' },
                        { label: 'Successful', value: jobs.filter(j => j.status === 'COMPLETED').length, icon: CheckCircle2, color: 'bg-emerald-50 text-emerald-600' },
                        { label: 'Failed', value: jobs.filter(j => j.status === 'FAILED').length, icon: AlertCircle, color: 'bg-rose-50 text-rose-600' },
                    ].map((stat, i) => (
                        <div key={i} className="bg-white p-6 rounded-3xl border border-slate-100 shadow-sm flex items-center justify-between">
                            <div>
                                <p className="text-sm font-medium text-slate-500 mb-1">{stat.label}</p>
                                <p className="text-3xl font-black text-slate-900">{stat.value}</p>
                            </div>
                            <div className={`${stat.color} p-4 rounded-2xl`}>
                                <stat.icon size={24} />
                            </div>
                        </div>
                    ))}
                </div>

                {/* Jobs List */}
                <div className="bg-white rounded-[2rem] border border-slate-100 shadow-xl shadow-slate-200/40 overflow-hidden">
                    <div className="px-8 py-6 border-b border-slate-50 flex items-center justify-between">
                        <h3 className="font-bold text-lg text-slate-800">Recent Analysis Tasks</h3>
                        <span className="text-xs font-semibold px-3 py-1 bg-slate-100 text-slate-500 rounded-full">LIVE PREVIEW</span>
                    </div>

                    <div className="overflow-x-auto">
                        <table className="w-full">
                            <thead>
                                <tr className="bg-slate-50/50 text-left text-xs font-bold text-slate-400 uppercase tracking-widest">
                                    <th className="px-8 py-4">Filename</th>
                                    <th className="px-8 py-4">Status</th>
                                    <th className="px-8 py-4">Progress</th>
                                    <th className="px-8 py-4 text-right">Date</th>
                                    <th className="px-8 py-4"></th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-50">
                                <AnimatePresence>
                                    {paginatedJobs.length > 0 ? (
                                        paginatedJobs.map((job) => (
                                            <motion.tr
                                                key={job.id}
                                                initial={{ opacity: 0 }}
                                                animate={{ opacity: 1 }}
                                                className="group hover:bg-medical-50/30 transition-colors"
                                            >
                                                <td className="px-8 py-5">
                                                    <div className="flex items-center gap-3">
                                                        <div className="p-2.5 bg-slate-100 text-slate-500 rounded-xl group-hover:bg-white group-hover:shadow-sm transition-all">
                                                            <FileText size={18} />
                                                        </div>
                                                        <span className="font-semibold text-slate-700">{job.filename}</span>
                                                    </div>
                                                </td>
                                                <td className="px-8 py-5">
                                                    <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-bold border ${getStatusColor(job.status)}`}>
                                                        {getStatusIcon(job.status)}
                                                        {job.status}
                                                    </span>
                                                </td>
                                                <td className="px-8 py-5">
                                                    <div className="w-40 flex items-center gap-3">
                                                        <div className="flex-grow bg-slate-100 h-1.5 rounded-full overflow-hidden">
                                                            <motion.div
                                                                className={`h-full ${job.status === 'FAILED' ? 'bg-rose-500' : 'bg-medical-500'}`}
                                                                initial={{ width: 0 }}
                                                                animate={{ width: `${job.progress || 0}%` }}
                                                                transition={{ duration: 1 }}
                                                            />
                                                        </div>
                                                        <span className="text-[10px] font-bold text-slate-400">{job.progress || 0}%</span>
                                                    </div>
                                                </td>
                                                <td className="px-8 py-5 text-right text-sm text-slate-500 font-medium">
                                                    {job.created_at?.toDate().toLocaleDateString()}
                                                </td>
                                                <td className="px-8 py-5 text-right">
                                                    <button
                                                        onClick={() => job.status === 'COMPLETED' && setSelectedJob(job)}
                                                        className={`p-2 rounded-lg transition-all ${job.status === 'COMPLETED'
                                                            ? 'text-slate-300 hover:text-medical-500 hover:bg-medical-50 cursor-pointer'
                                                            : 'text-slate-200 cursor-not-allowed opacity-30'
                                                            }`}
                                                        title={job.status === 'COMPLETED' ? "View Results" : "Analysis in progress..."}
                                                    >
                                                        <ChevronRight size={20} />
                                                    </button>
                                                </td>
                                            </motion.tr>
                                        ))
                                    ) : (
                                        <tr>
                                            <td colSpan="5" className="px-8 py-20 text-center">
                                                <div className="flex flex-col items-center opacity-40">
                                                    <FileText size={48} className="mb-4 text-slate-300" />
                                                    <p className="text-slate-500 font-medium italic">No analysis tasks found</p>
                                                </div>
                                            </td>
                                        </tr>
                                    )}
                                </AnimatePresence>
                            </tbody>
                        </table>
                    </div>

                    {/* Pagination Controls */}
                    <div className="px-8 py-6 bg-slate-50/30 border-t border-slate-100 flex flex-col sm:flex-row items-center justify-between gap-4">
                        <div className="flex items-center gap-4">
                            <span className="text-sm text-slate-500 font-medium">Rows per page:</span>
                            <select
                                value={itemsPerPage}
                                onChange={(e) => setItemsPerPage(Number(e.target.value))}
                                className="bg-white border border-slate-200 rounded-lg px-2 py-1 text-sm font-semibold text-slate-700 outline-none focus:border-medical-500 transition-all"
                            >
                                {[10, 25, 50, 100].map(size => (
                                    <option key={size} value={size}>{size}</option>
                                ))}
                            </select>
                            <span className="text-sm text-slate-400 font-medium">
                                Showing {Math.min(filteredJobs.length, (currentPage - 1) * itemsPerPage + 1)}-{Math.min(filteredJobs.length, currentPage * itemsPerPage)} of {filteredJobs.length}
                            </span>
                        </div>

                        <div className="flex items-center gap-2">
                            <button
                                onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                                disabled={currentPage === 1}
                                className="p-2 rounded-xl bg-white border border-slate-200 text-slate-600 hover:border-medical-500 hover:text-medical-500 disabled:opacity-30 disabled:cursor-not-allowed transition-all"
                            >
                                <ChevronRight size={18} className="rotate-180" />
                            </button>

                            <div className="flex items-center gap-1">
                                {[...Array(totalPages)].map((_, i) => (
                                    <button
                                        key={i + 1}
                                        onClick={() => setCurrentPage(i + 1)}
                                        className={`w-9 h-9 rounded-xl text-sm font-bold transition-all ${currentPage === i + 1
                                                ? 'bg-medical-500 text-white shadow-lg shadow-medical-500/20'
                                                : 'text-slate-400 hover:bg-slate-100'
                                            }`}
                                    >
                                        {i + 1}
                                    </button>
                                )).slice(Math.max(0, currentPage - 3), Math.min(totalPages, currentPage + 2))}
                            </div>

                            <button
                                onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
                                disabled={currentPage === totalPages || totalPages === 0}
                                className="p-2 rounded-xl bg-white border border-slate-200 text-slate-600 hover:border-medical-500 hover:text-medical-500 disabled:opacity-30 disabled:cursor-not-allowed transition-all"
                            >
                                <ChevronRight size={18} />
                            </button>
                        </div>
                    </div>
                </div>
            </main>

            {/* Floating Action Button for Mobile */}
            <button
                onClick={() => setIsModalOpen(true)}
                className="md:hidden fixed bottom-8 right-8 w-14 h-14 bg-medical-500 text-white rounded-2xl shadow-2xl flex items-center justify-center active:scale-90 transition-transform"
            >
                <Plus size={24} />
            </button>

            {/* Modals */}
            <NewJobModal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} />
            <JobResults job={selectedJob} isOpen={!!selectedJob} onClose={() => setSelectedJob(null)} />
        </div>
    );
};

export default Dashboard;
