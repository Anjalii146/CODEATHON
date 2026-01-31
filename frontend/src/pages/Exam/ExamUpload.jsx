import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Upload, FileText, CheckCircle, AlertCircle, Sparkles } from 'lucide-react';
import { Button } from "@/components/ui/button";
import Logo from "@/components/Logo";

const ExamUpload = () => {
    const [file, setFile] = useState(null);
    const navigate = useNavigate();
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [isDragging, setIsDragging] = useState(false);

    const handleFileChange = (e) => {
        const selectedFile = e.target.files[0];
        if (selectedFile) setFile(selectedFile);
    };

    const handleDragOver = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(true);
    };

    const handleDragEnter = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(true);
    };

    const handleDragLeave = (e) => {
        e.preventDefault();
        e.stopPropagation();
        // Only disable if we're leaving the main container
        if (e.currentTarget.contains(e.relatedTarget)) return;
        setIsDragging(false);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(false);
        const droppedFile = e.dataTransfer.files[0];
        if (droppedFile) setFile(droppedFile);
    };

    const handleUpload = async () => {
        if (!file) {
            alert('Please select a file first.');
            return;
        }

        setLoading(true);
        setError(null);

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('http://localhost:8000/api/exam/upload', {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                console.error("Upload error details:", errorData);
                throw new Error(errorData.detail || 'Upload failed');
            }

            const data = await response.json();
            navigate('/exam/start', { state: { examData: data } });

        } catch (err) {
            console.error(err);
            setError('Failed to upload/parse the exam paper. Ensure it matches the format.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-background text-foreground font-sans">
            {/* Navigation (Simplified for consistency) */}
            <nav className="fixed top-0 left-0 right-0 z-50 bg-background/80 backdrop-blur-md border-b border-border">
                <div className="container mx-auto px-4 h-16 flex items-center justify-between">
                    <Logo />
                    <Button variant="ghost" onClick={() => navigate(-1)} className="gap-2">
                        <ArrowLeft className="w-4 h-4" />
                        Back
                    </Button>
                </div>
            </nav>

            <main className="container mx-auto px-4 pt-32 pb-20 max-w-5xl">
                <div className="grid md:grid-cols-2 gap-12 items-center">

                    {/* Left Side: Text & Context */}
                    <div className="space-y-6 animate-fade-in">
                        <div className="inline-flex items-center gap-2 bg-blue-100 text-blue-700 px-4 py-2 rounded-full text-sm font-medium">
                            <Sparkles className="w-4 h-4" />
                            Voice-Enabled Exam Mode
                        </div>
                        <h1 className="text-4xl md:text-5xl font-bold leading-tight">
                            Upload Your <br />
                            <span className="text-primary">Exam Paper</span>
                        </h1>
                        <p className="text-lg text-muted-foreground">
                            Upload your question paper (PDF, DOCX, or TXT) to automatically convert it into an accessible audio exam.
                            Our system reads questions aloud and accepts voice commands for answers.
                        </p>

                        <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 text-amber-800 text-sm">
                            <strong>Format Tip:</strong> Ensure questions are numbered (1. Question...) and options are labeled (a) Option...).
                        </div>
                    </div>

                    {/* Right Side: Upload Card */}
                    <div className="relative">
                        {/* Decorative Blur */}
                        <div className="absolute -inset-1 bg-gradient-to-r from-blue-600 to-cyan-400 rounded-2xl blur opacity-20"></div>

                        <div className="relative bg-card text-card-foreground rounded-2xl shadow-xl border border-border p-8">
                            <h2 className="text-2xl font-bold mb-6 text-center">Start Exam Session</h2>

                            {/* Drag & Drop Zone */}
                            <div
                                className={`border-2 border-dashed rounded-xl p-10 text-center transition-colors cursor-pointer
                                    ${isDragging ? 'border-primary bg-primary/5' : 'border-muted-foreground/25 hover:border-primary/50 hover:bg-muted/50'}
                                    ${file ? 'bg-green-50 border-green-500' : ''}
                                `}
                                onDragOver={handleDragOver}
                                onDragLeave={handleDragLeave}
                                onDrop={handleDrop}
                                onClick={() => document.getElementById('file-upload').click()}
                            >
                                <input
                                    id="file-upload"
                                    type="file"
                                    accept=".pdf,.docx,.txt"
                                    onChange={handleFileChange}
                                    className="hidden"
                                />

                                {file ? (
                                    <div className="flex flex-col items-center text-green-600">
                                        <CheckCircle className="w-12 h-12 mb-4" />
                                        <p className="font-medium text-lg">{file.name}</p>
                                        <p className="text-sm opacity-70">Ready to upload</p>
                                    </div>
                                ) : (
                                    <div className="flex flex-col items-center text-muted-foreground">
                                        <Upload className="w-12 h-12 mb-4 text-primary/60" />
                                        <p className="font-medium text-lg text-foreground">Click or Drag file to upload</p>
                                        <p className="text-sm mt-2">Support for PDF, DOCX, TXT</p>
                                    </div>
                                )}
                            </div>

                            {error && (
                                <div className="mt-4 p-3 bg-red-100 text-red-700 rounded-lg flex items-center gap-2 text-sm">
                                    <AlertCircle className="w-4 h-4" />
                                    {error}
                                </div>
                            )}

                            {/* Action Button */}
                            <Button
                                onClick={handleUpload}
                                disabled={loading || !file}
                                variant="hero" // Assuming 'hero' variant exists in your button component based on Landing page
                                size="lg"
                                className="w-full mt-8 text-lg py-6"
                            >
                                {loading ? (
                                    <span className="flex items-center gap-2">
                                        Processing...
                                    </span>
                                ) : 'Start Audio Exam'}
                            </Button>
                        </div>
                    </div>
                </div>
            </main>
        </div>
    );
};

export default ExamUpload;
