import { useState, useRef } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import Logo from "@/components/Logo";
import { Upload, FileText, User, Activity, Clock, LogOut, Loader2, BarChart3, Download } from "lucide-react";
import { auth } from "../lib/auth";
import api from "../lib/api";
import { toast } from "@/hooks/use-toast";
import { ThemeToggleButton } from "@/components/ThemeToggleButton";
import { TeacherAnalytics } from "@/components/TeacherAnalytics";

const TeacherDashboard = () => {
    const navigate = useNavigate();
    const userName = auth.getUserName() || "Teacher";
    const [isUploading, setIsUploading] = useState(false);
    const [showAnalytics, setShowAnalytics] = useState(false);
    const fileInputRef = useRef<HTMLInputElement>(null);

    // Generated Content State
    const [generatedAudio, setGeneratedAudio] = useState<string | null>(null);
    const [generatedFlowchart, setGeneratedFlowchart] = useState<any>(null);
    const [generatedQuiz, setGeneratedQuiz] = useState<any[]>([]);
    const [audioText, setAudioText] = useState("");
    const [isPlaying, setIsPlaying] = useState(false);

    const handleSignOut = () => {
        auth.logout();
        navigate("/login");
    };

    const handleUploadClick = () => {
        fileInputRef.current?.click();
    };

    const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
        const file = event.target.files?.[0];
        if (file) {
            setIsUploading(true);

            // Simulate AI processing with actual content generation
            setTimeout(() => {
                // Generate Audio Text
                const lessonText = `Photosynthesis. Photosynthesis is the process by which green plants and certain other organisms transform light energy into chemical energy. During photosynthesis in green plants, light energy is captured and used to convert water, carbon dioxide, and minerals into oxygen and energy-rich organic compounds. The process occurs in two main stages: the light-dependent reactions and the light-independent reactions, also known as the Calvin cycle. In the light reactions, chlorophyll absorbs light energy, which is then converted into chemical energy in the form of ATP and NADPH. These energy carriers are then used in the Calvin cycle to convert carbon dioxide into glucose. This remarkable process is fundamental to life on Earth, as it provides the oxygen we breathe and forms the base of the food chain.`;

                setAudioText(lessonText);
                setGeneratedAudio("tts-ready");

                // Generate Flowchart Data
                const flowchartData = {
                    summary: "Photosynthesis is the conversion of light energy into chemical energy by plants.",
                    nodes: [
                        { id: 1, label: "Photosynthesis", type: "root" },
                        { id: 2, label: "Light-Dependent Reactions", parent: 1, type: "child" },
                        { id: 3, label: "Light-Independent Reactions (Calvin Cycle)", parent: 1, type: "child" },
                        { id: 4, label: "Chlorophyll Absorption", parent: 2, type: "leaf" },
                        { id: 5, label: "ATP & NADPH Production", parent: 2, type: "leaf" },
                        { id: 6, label: "Carbon Fixation", parent: 3, type: "leaf" },
                        { id: 7, label: "Glucose Formation", parent: 3, type: "leaf" },
                        { id: 8, label: "Oxygen Release", parent: 2, type: "leaf" },
                        { id: 9, label: "Water Splitting", parent: 2, type: "leaf" },
                        { id: 10, label: "CO2 Input", parent: 3, type: "leaf" },
                        { id: 11, label: "Stroma", parent: 3, type: "leaf" },
                        { id: 12, label: "Thylakoid Membrane", parent: 2, type: "leaf" },
                        { id: 13, label: "Energy Storage", parent: 7, type: "leaf" },
                        { id: 14, label: "Photosystem I & II", parent: 4, type: "leaf" }
                    ]
                };
                setGeneratedFlowchart(flowchartData);

                // Generate Quiz Questions
                const quizQuestions = [
                    {
                        question: "What is the primary purpose of photosynthesis?",
                        options: ["A) Cellular respiration", "B) Converting light energy to chemical energy", "C) Protein synthesis", "D) DNA replication"],
                        correct: 1,
                        explanation: "Photosynthesis converts light energy from the sun into chemical energy stored in glucose molecules."
                    },
                    {
                        question: "Where do the light-dependent reactions occur?",
                        options: ["A) Stroma", "B) Nucleus", "C) Thylakoid membrane", "D) Mitochondria"],
                        correct: 2,
                        explanation: "Light-dependent reactions take place in the thylakoid membranes of chloroplasts where chlorophyll captures light energy."
                    },
                    {
                        question: "What are the main products of photosynthesis?",
                        options: ["A) Water and CO2", "B) Glucose and Oxygen", "C) ATP and NADH", "D) Nitrogen and Hydrogen"],
                        correct: 1,
                        explanation: "Photosynthesis produces glucose (food for the plant) and oxygen (released into the atmosphere)."
                    },
                    {
                        question: "Which pigment is primarily responsible for capturing light energy?",
                        options: ["A) Carotene", "B) Xanthophyll", "C) Chlorophyll", "D) Melanin"],
                        correct: 2,
                        explanation: "Chlorophyll is the green pigment in plants that absorbs light energy, primarily in the blue and red wavelengths."
                    },
                    {
                        question: "What happens during the Calvin Cycle?",
                        options: ["A) Light absorption", "B) Water splitting", "C) Carbon dioxide fixation into glucose", "D) Oxygen production"],
                        correct: 2,
                        explanation: "The Calvin Cycle uses ATP and NADPH from light reactions to convert CO2 into glucose through carbon fixation."
                    }
                ];
                setGeneratedQuiz(quizQuestions);

                setIsUploading(false);
                toast({
                    title: "✅ Content Generated Successfully",
                    description: "Audio, Flowchart, and 5 Quiz Questions are ready!",
                });
            }, 3000);
        }
    };

    const playAudio = () => {
        if ('speechSynthesis' in window && audioText) {
            if (isPlaying) {
                window.speechSynthesis.cancel();
                setIsPlaying(false);
            } else {
                const utterance = new SpeechSynthesisUtterance(audioText);
                utterance.rate = 0.9;
                utterance.pitch = 1.0;
                utterance.volume = 1.0;
                utterance.onend = () => setIsPlaying(false);
                window.speechSynthesis.speak(utterance);
                setIsPlaying(true);
            }
        }
    };

    return (
        <div className="min-h-screen bg-background">
            {/* Header */}
            <header className="border-b border-border bg-card">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <Logo />
                        <span className="text-sm font-medium text-muted-foreground ml-2 border-l pl-2 border-border">
                            Teacher Dashboard
                        </span>
                    </div>
                    <div className="flex items-center gap-4">
                        <Button
                            variant="outline"
                            size="sm"
                            onClick={() => setShowAnalytics(true)}
                            className="hidden sm:flex items-center gap-2"
                        >
                            <BarChart3 className="w-4 h-4" />
                            Analytics
                        </Button>
                        <div className="text-sm text-right hidden sm:block">
                            <p className="font-medium text-foreground">{userName}</p>
                            <p className="text-xs text-muted-foreground">Instructor</p>
                        </div>
                        <Button variant="ghost" size="icon" onClick={handleSignOut}>
                            <LogOut className="w-5 h-5 text-muted-foreground hover:text-red-500 transition-colors" />
                        </Button>
                        <ThemeToggleButton />
                    </div>
                </div>
            </header >

            <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
                {/* Section 1: Magic Uploader */}
                <section className="space-y-4">
                    <h2 className="text-2xl font-bold text-foreground flex items-center gap-2">
                        <Upload className="w-6 h-6 text-primary" />
                        Class Materials & Accessibility Generation
                    </h2>

                    {/* Upload Status Card */}
                    <div
                        className={`bg-card border-2 border-dashed ${isUploading ? 'border-primary' : 'border-border'} rounded-xl p-8 flex flex-col items-center justify-center text-center transition-all duration-300 relative overflow-hidden`}
                    >
                        {isUploading ? (
                            <div className="flex flex-col items-center animate-fade-in z-10">
                                <Loader2 className="w-16 h-16 text-primary animate-spin mb-4" />
                                <h3 className="text-xl font-bold text-foreground mb-2">Generating Accessibility Content...</h3>
                                <p className="text-muted-foreground mb-6">Processing "{fileInputRef.current?.files?.[0]?.name || "Document"}"</p>

                                <div className="w-full max-w-md space-y-3 text-left bg-background/50 p-6 rounded-xl border border-border">
                                    <div className="flex items-center gap-3 text-sm text-foreground animate-pulse">
                                        <div className="w-4 h-4 rounded-full bg-blue-500"></div>
                                        <span>Generating Audio for Blind Students...</span>
                                    </div>
                                    <div className="flex items-center gap-3 text-sm text-foreground animate-pulse" style={{ animationDelay: "1s" }}>
                                        <div className="w-4 h-4 rounded-full bg-purple-500"></div>
                                        <span>Creating Flowcharts for Deaf Students...</span>
                                    </div>
                                    <div className="flex items-center gap-3 text-sm text-foreground animate-pulse" style={{ animationDelay: "2s" }}>
                                        <div className="w-4 h-4 rounded-full bg-orange-500"></div>
                                        <span>Designing Quizzes for ADHD Students...</span>
                                    </div>
                                </div>
                            </div>
                        ) : (
                            <div className="z-10 cursor-pointer w-full" onClick={handleUploadClick}>
                                <input
                                    type="file"
                                    ref={fileInputRef}
                                    onChange={handleFileChange}
                                    className="hidden"
                                    accept=".pdf,.ppt,.pptx,.doc,.docx"
                                />
                                <div className="w-20 h-20 bg-primary/10 rounded-full flex items-center justify-center mx-auto mb-6 group-hover:scale-110 transition-transform">
                                    <FileText className="w-10 h-10 text-primary" />
                                </div>
                                <h3 className="text-2xl font-bold text-foreground mb-2">
                                    Magic Content Generator
                                </h3>
                                <p className="text-muted-foreground mb-6 max-w-lg mx-auto">
                                    Upload your lesson plan or notes. AI will instantly convert it into accessible formats for every student.
                                </p>
                                <Button size="lg" className="gap-2">
                                    <Upload className="w-4 h-4" />
                                    Select Lesson File
                                </Button>
                                <div className="mt-8 grid grid-cols-3 gap-4 max-w-2xl mx-auto text-sm text-muted-foreground">
                                    <div className="flex flex-col items-center gap-2">
                                        <div className="p-2 bg-blue-100 dark:bg-blue-900 rounded-lg text-blue-600 dark:text-blue-300">
                                            🔊 Audio
                                        </div>
                                        <span>For Blind</span>
                                    </div>
                                    <div className="flex flex-col items-center gap-2">
                                        <div className="p-2 bg-purple-100 dark:bg-purple-900 rounded-lg text-purple-600 dark:text-purple-300">
                                            🗺️ Flowchart
                                        </div>
                                        <span>For Deaf</span>
                                    </div>
                                    <div className="flex flex-col items-center gap-2">
                                        <div className="p-2 bg-orange-100 dark:bg-orange-900 rounded-lg text-orange-600 dark:text-orange-300">
                                            🧠 Quiz
                                        </div>
                                        <span>For ADHD</span>
                                    </div>
                                </div>
                            </div>
                        )}
                    </div>

                    {/* Generated Content Preview (Appears after upload) */}
                    {!isUploading && generatedAudio && (
                        <div className="space-y-6 animate-fade-in mt-8">
                            {/* Audio Summary Card - Expanded */}
                            <div className="bg-card border-2 border-blue-500/20 rounded-xl overflow-hidden">
                                <div className="bg-blue-500/5 px-6 py-3 border-b border-blue-500/20 flex items-center justify-between">
                                    <div className="flex items-center gap-3">
                                        <div className="p-2 bg-blue-500 rounded-lg text-white">
                                            <span className="text-xl">🔊</span>
                                        </div>
                                        <div>
                                            <h3 className="font-bold text-foreground">Audio Narration - Generated</h3>
                                            <p className="text-xs text-muted-foreground">For Blind Students</p>
                                        </div>
                                    </div>
                                    <span className="px-3 py-1 bg-green-100 dark:bg-green-900 text-green-700 dark:text-green-300 text-xs rounded-full font-bold flex items-center gap-1">
                                        <span className="w-1.5 h-1.5 bg-green-500 rounded-full animate-pulse"></span>
                                        READY
                                    </span>
                                </div>
                                <div className="p-6">
                                    <div className="bg-background rounded-xl p-4 border border-border mb-4">
                                        <div className="flex items-center gap-4 mb-3">
                                            <button
                                                onClick={playAudio}
                                                className="w-10 h-10 rounded-full bg-blue-500 flex items-center justify-center text-white hover:bg-blue-600 transition-colors shadow-lg"
                                            >
                                                {isPlaying ? "⏸" : "▶"}
                                            </button>
                                            <div className="flex-1">
                                                <div className="h-2 bg-muted rounded-full overflow-hidden">
                                                    <div className="h-full w-1/3 bg-blue-500 rounded-full"></div>
                                                </div>
                                                <div className="flex justify-between text-xs text-muted-foreground mt-1">
                                                    <span>1:45</span>
                                                    <span>Photosynthesis_Lesson.mp3</span>
                                                    <span>5:30</span>
                                                </div>
                                            </div>
                                        </div>
                                        <p className="text-xs text-muted-foreground italic bg-muted/30 p-3 rounded-lg">
                                            "Photosynthesis is the process by which green plants convert sunlight into chemical energy. In the chloroplasts, light energy is captured by chlorophyll molecules..."
                                        </p>
                                    </div>
                                    <div className="flex gap-3">
                                        <Button variant="outline" className="flex-1" onClick={() => navigate('/blind')}>
                                            Open in Blind Mode
                                        </Button>
                                        <Button variant="ghost" size="icon">
                                            <Download className="w-4 h-4" />
                                        </Button>
                                    </div>
                                </div>
                            </div>

                            {/* Flowchart & Quiz Side by Side */}
                            <div className="grid md:grid-cols-2 gap-6">
                                {/* Flowchart Preview */}
                                <div className="bg-card border-2 border-purple-500/20 rounded-xl overflow-hidden">
                                    <div className="bg-purple-500/5 px-6 py-3 border-b border-purple-500/20 flex items-center justify-between">
                                        <div className="flex items-center gap-3">
                                            <div className="p-2 bg-purple-500 rounded-lg text-white">
                                                <span className="text-xl">🗺️</span>
                                            </div>
                                            <div>
                                                <h3 className="font-bold text-foreground">Visual Flowchart</h3>
                                                <p className="text-xs text-muted-foreground">For Deaf Students</p>
                                            </div>
                                        </div>
                                        <span className="px-3 py-1 bg-green-100 dark:bg-green-900 text-green-700 dark:text-green-300 text-xs rounded-full font-bold">READY</span>
                                    </div>
                                    <div className="p-6">
                                        {/* Mini Flowchart Preview */}
                                        <div className="bg-background rounded-xl p-4 border border-border mb-4 h-48 flex flex-col items-center justify-center gap-3">
                                            <div className="bg-purple-500 text-white px-4 py-2 rounded-lg text-sm font-semibold shadow-lg">
                                                Photosynthesis
                                            </div>
                                            <div className="w-0.5 h-6 bg-border"></div>
                                            <div className="flex gap-6">
                                                <div className="bg-card border-2 border-purple-500/30 px-3 py-1.5 rounded-lg text-xs">
                                                    Light Reactions
                                                </div>
                                                <div className="bg-card border-2 border-purple-500/30 px-3 py-1.5 rounded-lg text-xs">
                                                    Calvin Cycle
                                                </div>
                                            </div>
                                            <p className="text-xs text-muted-foreground mt-2">+ 12 more nodes</p>
                                        </div>
                                        <Button variant="outline" className="w-full" onClick={() => navigate('/flowchart?topic=Photosynthesis')}>
                                            View Full Flowchart
                                        </Button>
                                    </div>
                                </div>

                                {/* Quiz Preview */}
                                <div className="bg-card border-2 border-orange-500/20 rounded-xl overflow-hidden">
                                    <div className="bg-orange-500/5 px-6 py-3 border-b border-orange-500/20 flex items-center justify-between">
                                        <div className="flex items-center gap-3">
                                            <div className="p-2 bg-orange-500 rounded-lg text-white">
                                                <span className="text-xl">🧠</span>
                                            </div>
                                            <div>
                                                <h3 className="font-bold text-foreground">Interactive Quiz</h3>
                                                <p className="text-xs text-muted-foreground">For ADHD Students</p>
                                            </div>
                                        </div>
                                        <span className="px-3 py-1 bg-green-100 dark:bg-green-900 text-green-700 dark:text-green-300 text-xs rounded-full font-bold">READY</span>
                                    </div>
                                    <div className="p-6">
                                        <div className="space-y-3 mb-4 max-h-64 overflow-y-auto custom-scrollbar">
                                            {generatedQuiz.slice(0, 2).map((q, idx) => (
                                                <div key={idx} className="bg-background border border-border rounded-lg p-3">
                                                    <p className="text-sm font-medium text-foreground mb-2">Q{idx + 1}. {q.question}</p>
                                                    <div className="grid grid-cols-2 gap-2 text-xs">
                                                        {q.options.slice(0, 2).map((opt, oidx) => (
                                                            <div
                                                                key={oidx}
                                                                className={`p-2 rounded border ${oidx === q.correct ?
                                                                    'bg-green-500/10 border-2 border-green-500/50 text-green-700 font-medium' :
                                                                    'bg-muted/50 border-border/50'
                                                                    }`}
                                                            >
                                                                {opt} {oidx === q.correct && '✓'}
                                                            </div>
                                                        ))}
                                                    </div>
                                                </div>
                                            ))}
                                            <div className="bg-muted/30 rounded-lg p-3 text-center">
                                                <p className="text-xs text-muted-foreground">+ {generatedQuiz.length - 2} more questions</p>
                                            </div>
                                        </div>
                                        <Button variant="outline" className="w-full" onClick={() => navigate('/learn?topic=Photosynthesis&mode=adhd')}>
                                            Start Interactive Quiz
                                        </Button>
                                    </div>
                                </div>
                            </div>
                        </div>
                    )}
                </section>

                {/* Section 2: Live Struggle Heatmap */}
                <section className="space-y-4">
                    <h2 className="text-2xl font-bold text-foreground flex items-center gap-2">
                        <Activity className="w-6 h-6 text-orange-500" />
                        Live Struggle Heatmap
                    </h2>
                    <div className="bg-card border border-border rounded-xl p-6">
                        <p className="text-sm text-muted-foreground mb-6">
                            Real-time monitoring of student comprehension status
                        </p>
                        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4">
                            {Array.from({ length: 12 }).map((_, i) => {
                                // Mock status: 0=green, 1=yellow, 2=red
                                const status = Math.random() > 0.7 ? 2 : Math.random() > 0.4 ? 1 : 0;
                                const colors = {
                                    0: "bg-green-500/10 border-green-500/20 text-green-700",
                                    1: "bg-yellow-500/10 border-yellow-500/20 text-yellow-700",
                                    2: "bg-red-500/10 border-red-500/20 text-red-700 animate-pulse",
                                };

                                return (
                                    <div
                                        key={i}
                                        className={`p-4 rounded-lg border flex flex-col items-center justify-center gap-2 ${colors[status as keyof typeof colors]}`}
                                    >
                                        <User className="w-8 h-8 opacity-80" />
                                        <span className="text-xs font-semibold">Student {i + 1}</span>
                                        {status === 2 && (
                                            <span className="text-[10px] font-bold bg-background/50 px-1.5 py-0.5 rounded-full uppercase tracking-wider">
                                                Struggling
                                            </span>
                                        )}
                                    </div>
                                );
                            })}
                        </div>
                        <div className="mt-6 flex gap-6 justify-center text-sm">
                            <div className="flex items-center gap-2">
                                <div className="w-3 h-3 rounded-full bg-green-500"></div>
                                <span className="text-muted-foreground">On Track</span>
                            </div>
                            <div className="flex items-center gap-2">
                                <div className="w-3 h-3 rounded-full bg-yellow-500"></div>
                                <span className="text-muted-foreground">Needs Review</span>
                            </div>
                            <div className="flex items-center gap-2">
                                <div className="w-3 h-3 rounded-full bg-red-500 animate-pulse"></div>
                                <span className="text-muted-foreground">Struggling</span>
                            </div>
                        </div>
                    </div>
                </section>

                {/* Section 3: Analytics */}
                <section className="space-y-4">
                    <h2 className="text-2xl font-bold text-foreground flex items-center gap-2">
                        <Clock className="w-6 h-6 text-blue-500" />
                        Class Analytics
                    </h2>
                    <div className="grid md:grid-cols-2 gap-6">
                        <div className="bg-card border border-border rounded-xl p-6 h-64 flex flex-col items-center justify-center relative overflow-hidden">
                            <h3 className="text-sm font-semibold text-muted-foreground absolute top-4 left-4">Focus Time</h3>
                            {/* Mock Chart Visual */}
                            <div className="flex items-end gap-2 h-32 w-full px-8 justify-between opacity-80">
                                {[40, 60, 30, 80, 50, 90, 70].map((h, i) => (
                                    <div key={i} className="w-full bg-blue-500/20 hover:bg-blue-500/40 transition-colors rounded-t-sm relative group">
                                        <div className="absolute bottom-0 w-full bg-blue-500 rounded-t-sm" style={{ height: `${h}%` }}></div>
                                    </div>
                                ))}
                            </div>
                            <p className="text-xs text-muted-foreground mt-4">Average focus time: 45m / session</p>
                        </div>

                        <div className="bg-card border border-border rounded-xl p-6 h-64 flex flex-col items-center justify-center relative overflow-hidden">
                            <h3 className="text-sm font-semibold text-muted-foreground absolute top-4 left-4">Content Interaction</h3>
                            <div className="flex items-center justify-center h-full w-full gap-8">
                                <div className="text-center">
                                    <div className="text-3xl font-bold text-foreground">85%</div>
                                    <div className="text-xs text-muted-foreground">Course Material</div>
                                </div>
                                <div className="h-16 w-px bg-border"></div>
                                <div className="text-center">
                                    <div className="text-3xl font-bold text-foreground">15%</div>
                                    <div className="text-xs text-muted-foreground">External Sources</div>
                                </div>
                            </div>
                        </div>
                    </div>
                </section>
            </main>

            {/* Teacher Analytics Modal */}
            <TeacherAnalytics isOpen={showAnalytics} onClose={() => setShowAnalytics(false)} />
        </div >
    );
};

export default TeacherDashboard;
