import React from 'react';
import { X, FileText, CheckCircle2, AlertCircle, Info, Hash, Activity } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const JobResults = ({ job, isOpen, onClose }) => {
    if (!job || !isOpen) return null;

    const results = job.results || { hcc_matches: [], regex_matches: [], extracted_conditions: [] };
    const hccMatches = results.hcc_matches || [];
    const extractedConditions = results.extracted_conditions || [];

    // Union of all HCC codes found
    const hccCodes = new Set(hccMatches.map(m => m.icd_10_code));

    return (
        <AnimatePresence>
            <div className="fixed inset-0 z-[70] flex items-center justify-end p-0 md:p-6">
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    onClick={onClose}
                    className="absolute inset-0 bg-slate-900/40 backdrop-blur-sm"
                />

                <motion.div
                    initial={{ x: '100%' }}
                    animate={{ x: 0 }}
                    exit={{ x: '100%' }}
                    transition={{ type: 'spring', damping: 25, stiffness: 200 }}
                    className="bg-white w-full max-w-2xl h-full md:h-auto md:max-h-[90vh] md:rounded-[2.5rem] shadow-2xl relative z-10 overflow-hidden flex flex-col"
                >
                    {/* Header */}
                    <div className="px-8 py-6 border-b border-slate-100 flex items-center justify-between bg-medical-50/50">
                        <div className="flex items-center gap-4">
                            <div className="p-3 bg-white rounded-2xl shadow-sm border border-slate-100 text-medical-500">
                                <FileText size={24} />
                            </div>
                            <div>
                                <h3 className="text-xl font-extrabold text-slate-900">{job.filename}</h3>
                                <p className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">Analysis Results</p>
                            </div>
                        </div>
                        <button onClick={onClose} className="p-2 hover:bg-white rounded-full shadow-sm transition-all text-slate-400 hover:text-slate-600">
                            <X size={20} />
                        </button>
                    </div>

                    <div className="flex-grow overflow-y-auto p-8 custom-scrollbar space-y-8">
                        {/* HCC Matches Section */}
                        <section>
                            <div className="flex items-center justify-between mb-4">
                                <h4 className="flex items-center gap-2 text-sm font-black text-slate-400 uppercase tracking-widest">
                                    <CheckCircle2 size={16} className="text-emerald-500" />
                                    HCC Relevant Matches
                                </h4>
                                <span className="text-xs font-bold text-emerald-600 px-2 py-0.5 bg-emerald-50 rounded-lg">
                                    {hccMatches.length} Found
                                </span>
                            </div>

                            {hccMatches.length > 0 ? (
                                <div className="grid grid-cols-1 gap-3">
                                    {hccMatches.map((match, i) => (
                                        <div key={i} className="flex items-center justify-between p-4 rounded-2xl bg-emerald-50/50 border border-emerald-100 group hover:border-emerald-300 transition-all">
                                            <div className="flex items-center gap-3">
                                                <div className="p-2 bg-white rounded-xl shadow-sm text-emerald-600">
                                                    <Hash size={14} />
                                                </div>
                                                <span className="font-bold text-slate-700">{match.condition_name}</span>
                                            </div>
                                            <span className="font-black text-emerald-700 bg-white px-3 py-1 rounded-lg text-sm shadow-sm">
                                                {match.icd_10_code}
                                            </span>
                                        </div>
                                    ))}
                                </div>
                            ) : (
                                <div className="p-8 rounded-3xl border border-dashed border-slate-200 text-center opacity-50">
                                    <p className="text-sm font-medium text-slate-500">No HCC relevant codes detected.</p>
                                </div>
                            )}
                        </section>

                        {/* All Extracted Conditions Section */}
                        <section>
                            <div className="flex items-center justify-between mb-4">
                                <h4 className="flex items-center gap-2 text-sm font-black text-slate-400 uppercase tracking-widest">
                                    <Info size={16} className="text-medical-500" />
                                    Extracted Findings
                                </h4>
                            </div>

                            <div className="overflow-hidden border border-slate-100 rounded-3xl shadow-sm">
                                <table className="w-full">
                                    <thead className="bg-slate-50 text-left text-[10px] font-bold text-slate-400 uppercase tracking-widest">
                                        <tr>
                                            <th className="px-6 py-3">Condition</th>
                                            <th className="px-6 py-3">Code</th>
                                            <th className="px-6 py-3 text-right">HCC</th>
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-slate-50">
                                        {extractedConditions.map((cond, i) => {
                                            const isHCC = hccCodes.has(cond.icd_10_code);
                                            return (
                                                <tr key={i} className="text-sm group hover:bg-slate-50/50 transition-colors">
                                                    <td className="px-6 py-4 font-semibold text-slate-700">{cond.condition_name}</td>
                                                    <td className="px-6 py-4">
                                                        <code className="text-[11px] font-bold py-1 px-2 bg-slate-100 rounded text-slate-600">
                                                            {cond.icd_10_code}
                                                        </code>
                                                    </td>
                                                    <td className="px-6 py-4 text-right">
                                                        {isHCC ? (
                                                            <span className="inline-flex w-2 h-2 rounded-full bg-emerald-500 shadow-sm shadow-emerald-500/50"></span>
                                                        ) : (
                                                            <span className="inline-flex w-2.5 h-2.5 rounded-full bg-red-600 shadow-sm shadow-red-600/40"></span>
                                                        )}
                                                    </td>
                                                </tr>
                                            );
                                        })}
                                    </tbody>
                                </table>
                            </div>
                        </section>
                    </div>

                    {/* Footer Info */}
                    <div className="px-8 py-6 bg-slate-50/50 border-t border-slate-100">
                        <div className="flex items-center gap-2 text-[10px] text-slate-400 font-bold uppercase tracking-[0.15em]">
                            <Activity size={12} />
                            AI Inference Confidence: High
                        </div>
                    </div>
                </motion.div>
            </div>
        </AnimatePresence>
    );
};

export default JobResults;
