import { useState, useEffect, useRef } from "react";
import { Link, useSearchParams } from "react-router-dom";

declare global {
  interface Window {
    YT: any;
    onYouTubeIframeAPIReady: () => void;
  }
}
import api from "@/lib/api";
import { auth } from "../lib/auth";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { toast } from "@/hooks/use-toast";
import { Progress } from "@/components/ui/progress";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";
import Logo from "@/components/Logo";
import {
  ArrowLeft,
  ChevronLeft,
  ChevronRight,
  Music,
  MessageSquare,
  GitBranch,
  Video,
  HelpCircle,
  Send,
  Image as ImageIcon,
  Play,
  Upload,
  Book,
  CheckCircle2,
  RotateCcw,
} from "lucide-react";
import AICompanion from "@/components/AICompanion";
import BionicText from "@/components/BionicText";
import InteractiveAvatar from "@/components/InteractiveAvatar";

const LearnMode = () => {
  const [searchParams] = useSearchParams();
  const userId = auth.getUserId(); // Get user ID from auth
  const mode = searchParams.get("mode") || "adhd";

  const [progress, setProgress] = useState(0);
  const [isMusicEnabled, setIsMusicEnabled] = useState(true);
  const [currentSlide, setCurrentSlide] = useState(0);
  const [youtubeUrl, setYoutubeUrl] = useState("");
  const [showQuiz, setShowQuiz] = useState(false);
  const [doubtInput, setDoubtInput] = useState("");
  const [videoTime, setVideoTime] = useState(0);
  const videoRef = useRef<HTMLVideoElement>(null);
  const ytPlayerRef = useRef<any>(null);
  const transcriptRef = useRef<HTMLDivElement>(null);
  const contentRef = useRef<HTMLDivElement>(null);

  // Quiz State
  const [activeQuestionIndex, setActiveQuestionIndex] = useState(0);

  const handleNextQuestion = () => {
    if (activeQuestionIndex < quizQuestions.length - 1) {
      setActiveQuestionIndex(prev => prev + 1);
    }
  };

  // Dynamic State
  const [topic, setTopic] = useState("");
  const [slides, setSlides] = useState([
    {
      title: "Welcome",
      content: "Loading your personalized lesson...",
      hasVideo: false,
    }
  ]);
  const [quizQuestions, setQuizQuestions] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [generatedImage, setGeneratedImage] = useState<string | null>(null);

  // Video Summary State
  const [generatedVideo, setGeneratedVideo] = useState<string | null>(null);
  const [showVideo, setShowVideo] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [videoTranscript, setVideoTranscript] = useState<string | null>(null);
  const [isPollingVideo, setIsPollingVideo] = useState(false);
  const [showQuickSummary, setShowQuickSummary] = useState(false);
  const [isLessonComplete, setIsLessonComplete] = useState(false);

  const sessionIdParam = searchParams.get("sessionId");

  // Initialize from URL params or Session ID
  useEffect(() => {
    // Session ID Restoration
    if (sessionIdParam) {
      const fetchSession = async () => {
        setIsLoading(true);
        try {
          const res = await api.get(`/api/learn/session/${sessionIdParam}`);
          const data = res.data.data; // The actual content is nested in 'data'

          if (data) {
            setSlides(data.slides || []);
            setQuizQuestions(data.quiz || []);
            if (data.image) setGeneratedImage(data.image);
            if (data.video_summary) setGeneratedVideo(data.video_summary);
            if (data.transcript) setVideoTranscript(data.transcript);
            setTopic(res.data.title);

            // Reset Progress Logic
            setCurrentSlide(0);
            setProgress(0);
            setActiveQuestionIndex(0);
            setUserAnswers({});
          }
        } catch (e) {
          console.error("Failed to restore session", e);
        } finally {
          setIsLoading(false);
        }
      };
      fetchSession();
      return;
    }

    // Normal Load (URL or Topic)
    const urlParam = searchParams.get("url");
    const topicParam = searchParams.get("topic");
    const instructionParam = searchParams.get("instruction");

    if (urlParam) {
      setYoutubeUrl(urlParam);
      handleLoadContent("video", urlParam, instructionParam);
    } else if (topicParam) {
      setTopic(topicParam);
      handleLoadContent("topic", topicParam, instructionParam);
    }
  }, [searchParams]);

  const handleLoadContent = async (type: "video" | "topic", value: string, instruction: string | null = null) => {
    setIsLoading(true);
    // CRITICAL: Reset Quiz and Progress State for new content
    setActiveQuestionIndex(0);
    setUserAnswers({});
    setProgress(0);
    setCurrentSlide(0);
    setQuizQuestions([]); // Clear old questions first

    try {
      let res;
      // Unified API call for both Topic and Video (URL treated as topic)
      res = await api.post("/api/learn/explain", {
        topic: value,
        mode,
        instruction,
        user_id: userId || "guest",
        is_video: type === "video"  // Flag to help backend distinguish
      });

      if (res.data.image) setGeneratedImage(res.data.image);
      if (res.data.video_summary) {
        console.log("🎥 Video Summary received instantly");
        setGeneratedVideo(res.data.video_summary);
      }
      if (res.data.transcript) setVideoTranscript(res.data.transcript);

      // NEW: Capture session_id and start polling for video
      if (res.data.session_id) {
        setSessionId(res.data.session_id);
        setIsPollingVideo(true);
        console.log("📹 Started polling for video, session:", res.data.session_id);
      }

      setSlides(res.data.slides);
      setQuizQuestions(res.data.quiz);
      // currentSlide is already 0 from reset above
    } catch (e) {
      console.error("Failed to load content", e);
      setSlides([{ title: "Error", content: "Failed to generate lesson. Please try again.", hasVideo: false }]);
    } finally {
      setIsLoading(false);
    }
  };

  // Manual Trigger (e.g. from input box)
  const handleManualLoad = () => {
    if (topic.startsWith("http")) {
      setYoutubeUrl(topic);
      handleLoadContent("video", topic);
    } else {
      handleLoadContent("topic", topic);
    }
  };


  // YouTube API Integration
  useEffect(() => {
    const videoToPlay = (showVideo && generatedVideo) ? generatedVideo : youtubeUrl;
    if (!videoToPlay) return;

    const isYoutube = videoToPlay.includes('youtube.com') || videoToPlay.includes('youtu.be');
    if (!isYoutube) return;

    // Load YT API if not present
    if (!window.YT) {
      const tag = document.createElement('script');
      tag.src = "https://www.youtube.com/iframe_api";
      const firstScriptTag = document.getElementsByTagName('script')[0];
      firstScriptTag.parentNode?.insertBefore(tag, firstScriptTag);
    }

    let interval: any;

    const initPlayer = () => {
      if (ytPlayerRef.current) {
        try { ytPlayerRef.current.destroy(); } catch (e) { }
      }

      const videoId = getYoutubeId(videoToPlay);
      ytPlayerRef.current = new window.YT.Player('yt-player-frame', {
        videoId: videoId,
        playerVars: {
          autoplay: 1,
          modestbranding: 1,
          rel: 0,
          iv_load_policy: 3,
        },
        events: {
          'onStateChange': (event: any) => {
            if (event.data === window.YT.PlayerState.PLAYING) {
              if (interval) clearInterval(interval);
              interval = setInterval(() => {
                if (ytPlayerRef.current?.getCurrentTime) {
                  const currentTime = ytPlayerRef.current.getCurrentTime();
                  setVideoTime(currentTime);
                }
              }, 100); // 100ms for smoother tracking
            } else {
              clearInterval(interval);
            }
          }
        }
      });
    };

    if (window.YT && window.YT.Player) {
      initPlayer();
    } else {
      window.onYouTubeIframeAPIReady = initPlayer;
    }

    return () => {
      clearInterval(interval);
    };
  }, [showVideo, generatedVideo, youtubeUrl]);

  // YouTube ID Extraction Helper
  const getYoutubeId = (url: string) => {
    if (!url) return "";
    try {
      if (url.includes('v=')) return url.split('v=')[1].split('&')[0];
      if (url.includes('youtu.be/')) return url.split('youtu.be/')[1].split('?')[0];
      return url.split('/').pop()?.split('?')[0] || "";
    } catch (e) {
      return "";
    }
  };

  // Parse Transcript Helper
  const parsedTranscript = videoTranscript ? videoTranscript.split('\n').filter(line => line.trim()).map(segment => {
    // Matches: [00:00:00] Text OR 00:00:00 - Text
    const match = segment.match(/(?:\[)?(\d{2}:\d{2}:\d{2})(?:\])?\s*(?:-\s*)?(.*)/);
    if (match) {
      const parts = match[1].split(':');
      const seconds = parseInt(parts[0]) * 3600 + parseInt(parts[1]) * 60 + parseInt(parts[2]);
      return { time: seconds, text: match[2].trim() };
    }
    return { time: 0, text: segment.trim() };
  }) : [];

  // Auto-scroll transcript
  useEffect(() => {
    const activeIndex = parsedTranscript.findIndex((s, i) => {
      const nextTime = parsedTranscript[i + 1]?.time || 999999;
      return videoTime >= s.time && videoTime < nextTime;
    });

    if (activeIndex !== -1 && transcriptRef.current) {
      const activeElement = transcriptRef.current.children[activeIndex] as HTMLElement;
      if (activeElement) {
        activeElement.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      }
    }
  }, [videoTime, parsedTranscript]);

  const handleJumpToTime = (seconds: number) => {
    setVideoTime(seconds);
    if (ytPlayerRef.current?.seekTo) {
      ytPlayerRef.current.seekTo(seconds, true);
      ytPlayerRef.current.playVideo();
    } else if (videoRef.current) {
      videoRef.current.currentTime = seconds;
      videoRef.current.play();
    }
  };

  // Poll for video completion
  useEffect(() => {
    if (!isPollingVideo || !sessionId) return;

    console.log("🔄 Polling for video...");

    const pollForVideo = async () => {
      try {
        const res = await api.get(`/api/learn/session/${sessionId}`);
        const videoData = res.data.data?.video_summary;
        const transcriptData = res.data.data?.transcript;

        if (videoData) {
          console.log("✅ Video ready! Stopping poll.");
          setGeneratedVideo(videoData);
          if (transcriptData) setVideoTranscript(transcriptData);
          setIsPollingVideo(false);  // Stop polling
        }
      } catch (error) {
        console.error("Polling error:", error);
      }
    };

    // Initial immediate poll
    pollForVideo();

    // Poll every 30 seconds
    const interval = setInterval(pollForVideo, 30000);

    // Cleanup on unmount or when polling stops
    return () => clearInterval(interval);
  }, [isPollingVideo, sessionId]);


  const [userAnswers, setUserAnswers] = useState<Record<number, number>>({});

  // Calculate progress based on correct answers
  useEffect(() => {
    if (quizQuestions.length === 0) return;

    let correctCount = 0;
    Object.entries(userAnswers).forEach(([qIndex, optionIndex]) => {
      const qIdx = parseInt(qIndex);
      if (quizQuestions[qIdx].correct === optionIndex) {
        correctCount++;
      }
    });

    const newProgress = Math.round((correctCount / quizQuestions.length) * 100);
    setProgress(newProgress);
  }, [userAnswers, quizQuestions]);


  const handleQuizOptionClick = (questionIndex: number, optionIndex: number) => {
    // Prevent changing answer if already answered
    if (userAnswers[questionIndex] !== undefined) return;

    setUserAnswers((prev) => ({
      ...prev,
      [questionIndex]: optionIndex,
    }));
  };

  const handleNextSlide = () => {
    if (currentSlide < slides.length - 1) {
      setCurrentSlide(currentSlide + 1);
    }
  };

  const handlePrevSlide = () => {
    if (currentSlide > 0) {
      setCurrentSlide(currentSlide - 1);
    }
  };

  // File Upload State
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      // For now, treat file name as specific context/topic since backend file parsing isn't connected yet.
      // Continuity: Reload with file context
      setTopic(`Analysis of ${file.name}`);
      handleLoadContent("topic", `Analysis of uploaded file: ${file.name}`, "Analyze this document context");
    }
  };

  const handleAskDoubt = () => {
    if (!doubtInput.trim()) return;

    const input = doubtInput.trim();
    setDoubtInput("");

    // Continuity Logic: Check if it's a new topic or URL
    if (input.startsWith("http")) {
      setYoutubeUrl(input);
      handleLoadContent("video", input);
    } else {
      // Assume it's a new topic or question requiring a full explanation
      setTopic(input);
      handleLoadContent("topic", input);
    }
  };

  return (
    <div className="min-h-screen bg-background flex flex-col">
      {/* ... Header ... */}
      {/* ... Header ... */}
      <header className="bg-card border-b border-border p-4 sticky top-0 z-50">
        <div className="container mx-auto flex items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <Link
              to="/dashboard"
              className="p-2 rounded-lg hover:bg-accent transition-colors"
            >
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <Logo />
          </div>

          <div className="flex-1 max-w-md">
            <div className="flex items-center gap-3">
              <Progress value={progress} className="flex-1" />
              <span className="text-sm font-medium text-foreground">
                {progress}%
              </span>
            </div>
          </div>

          {mode === "adhd" && (
            <div className="flex items-center gap-2">
              <Music className="w-4 h-4 text-muted-foreground" />
              <Switch
                checked={isMusicEnabled}
                onCheckedChange={setIsMusicEnabled}
                aria-label="Toggle background music"
              />
              <Label className="text-sm text-muted-foreground">Focus Music</Label>
              {isMusicEnabled && (
                <audio
                  autoPlay
                  loop
                  onLoadedMetadata={(e) => e.currentTarget.volume = 0.1}
                >
                  <source src="/focus_music.mp4" type="audio/mp4" />
                </audio>
              )}
            </div>
          )}
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 flex overflow-hidden relative">
        <div className="absolute top-0 left-0 w-full h-full bg-[radial-gradient(ellipse_at_top_left,_var(--tw-gradient-stops))] from-primary/5 via-background to-background -z-10" />

        <div className="flex-1 p-4 h-full overflow-y-auto custom-scrollbar" ref={contentRef}>
          <div className="max-w-[1600px] mx-auto grid grid-cols-1 lg:grid-cols-12 gap-4 h-fit">

            {/* LEFT COLUMN (WIDER - 8/12) */}
            <div className="lg:col-span-8 flex flex-col gap-4 h-fit">

              {/* 1. Unified Video Display Area */}
              <div className="flex flex-col gap-4">
                {((showVideo && generatedVideo) || youtubeUrl) ? (
                  <div className="aspect-video bg-black rounded-3xl overflow-hidden shadow-2xl relative ring-1 ring-white/10 group">
                    {(((showVideo && generatedVideo) || youtubeUrl)?.includes('youtube.com') || ((showVideo && generatedVideo) || youtubeUrl)?.includes('youtu.be')) ? (
                      <div className="absolute inset-0 w-full h-full">
                        <div id="yt-player-frame" className="w-full h-full"></div>
                        <div className="absolute inset-0 pointer-events-none bg-gradient-to-t from-black/20 to-transparent group-hover:opacity-0 transition-opacity" />
                      </div>
                    ) : (
                      <video
                        ref={videoRef}
                        key={(showVideo && generatedVideo) ? generatedVideo : youtubeUrl}
                        controls
                        autoPlay
                        onTimeUpdate={(e) => setVideoTime(e.currentTarget.currentTime)}
                        className="w-full h-full object-contain bg-black"
                        src={(showVideo && generatedVideo) ? (generatedVideo?.startsWith('http') ? generatedVideo : `data:video/mp4;base64,${generatedVideo}`) : youtubeUrl}
                      >
                        Your browser doesn't support video playback.
                      </video>
                    )}
                    {showVideo && (
                      <button
                        onClick={() => setShowVideo(false)}
                        className="absolute top-4 right-4 bg-black/60 hover:bg-black/80 backdrop-blur-sm text-white px-4 py-2 rounded-lg text-sm font-medium transition-all z-10 border border-white/20 shadow-xl"
                      >
                        ← Back to Visuals
                      </button>
                    )}
                  </div>
                ) : (
                  <div className="bg-card/50 backdrop-blur-sm rounded-3xl overflow-hidden border border-border/50 shadow-xl relative aspect-video group">
                    <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/10 via-purple-500/10 to-pink-500/10 flex flex-col items-center justify-center p-8">
                      {generatedImage ? (
                        <img src={`data:image/png;base64,${generatedImage}`} alt="AI Visual" className="w-full h-full object-cover transition-transform hover:scale-105 duration-1000" />
                      ) : (
                        <div className="flex flex-col items-center text-center animate-pulse">
                          <div className="w-20 h-20 bg-primary/20 rounded-full flex items-center justify-center mb-4">
                            <ImageIcon className="w-10 h-10 text-primary" />
                          </div>
                          <p className="text-lg font-semibold text-foreground">Generating Visuals...</p>
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </div>


              {/* 3. Doubt Box - Large & Compact */}
              <div className="bg-card rounded-2xl p-1 border border-border shadow-lg flex items-center gap-2 pr-2 group transition-all ring-1 ring-primary/5 focus-within:ring-primary/20">
                <div className="bg-primary/10 p-4 rounded-xl cursor-pointer hover:bg-primary/20 transition-colors" onClick={() => fileInputRef.current?.click()}>
                  <Upload className="w-5 h-5 text-primary" />
                </div>
                <input type="file" ref={fileInputRef} className="hidden" onChange={handleFileUpload} />
                <Input
                  placeholder="Ask a doubt or deepen your understanding..."
                  value={doubtInput}
                  onChange={(e) => setDoubtInput(e.target.value)}
                  className="border-none shadow-none focus-visible:ring-0 bg-transparent text-lg h-14"
                  onKeyPress={(e) => e.key === "Enter" && handleAskDoubt()}
                />
                <Button size="icon" className="h-12 w-12 rounded-xl shadow-md" onClick={handleAskDoubt}>
                  <Send className="w-5 h-5" />
                </Button>
              </div>

              {/* 4. Avatar & Insight Row */}
              <div className="grid grid-cols-1 md:grid-cols-12 gap-4">
                <div className="md:col-span-4 relative group scale-90 origin-left">
                  <InteractiveAvatar />
                </div>

                <div className="md:col-span-8 bg-card rounded-3xl p-6 border border-border shadow-sm flex flex-col justify-center min-h-[120px] relative overflow-hidden">
                  <div className="absolute top-0 right-0 w-32 h-32 bg-primary/5 rounded-full -mr-16 -mt-16 blur-3xl opacity-50" />
                  {(() => {
                    const q = quizQuestions[activeQuestionIndex];
                    if (!q) return <div className="text-center text-muted-foreground opacity-50 italic">Insights will appear here...</div>;
                    const isAnswered = userAnswers[activeQuestionIndex] !== undefined;

                    if (isAnswered) {
                      return (
                        <div className="animate-in fade-in zoom-in-95 h-full flex flex-col">
                          <div className="flex items-center gap-2 mb-2">
                            <div className="p-1.5 bg-amber-100 rounded-lg text-amber-600">
                              <span className="text-sm">💡</span>
                            </div>
                            <h4 className="font-bold text-[10px] text-amber-700 uppercase tracking-widest">Mind Insight</h4>
                          </div>
                          <p className="text-sm text-amber-900/80 leading-relaxed font-medium italic">
                            "{q.explanation || "Great work! You've grasped this concept."}"
                          </p>
                          <div className="mt-4 flex gap-3">
                            {activeQuestionIndex < quizQuestions.length - 1 ? (
                              <Button onClick={handleNextQuestion} className="w-full bg-primary hover:bg-primary/90 text-white rounded-xl h-10 shadow-lg shadow-primary/20 text-xs font-bold transition-all">
                                Next Concept <ChevronRight className="w-4 h-4 ml-1" />
                              </Button>
                            ) : (
                              <Button
                                onClick={() => {
                                  setIsLessonComplete(true);
                                  toast({ title: "Lesson Mastered! 🏆", description: "You've completed all questions." });
                                }}
                                className="w-full bg-green-500 hover:bg-green-600 text-white rounded-xl h-10 shadow-lg shadow-green-500/20 text-xs font-bold transition-all"
                              >
                                Finish Lesson <CheckCircle2 className="w-4 h-4 ml-1" />
                              </Button>
                            )}
                          </div>
                        </div>
                      );
                    } else {
                      return (
                        <div className="h-full flex flex-col items-center justify-center text-center opacity-40">
                          <p className="text-xs font-semibold text-muted-foreground">Answer the question on the right to unlock insights</p>
                        </div>
                      );
                    }
                  })()}
                </div>
              </div>
            </div>

            {/* RIGHT COLUMN (TRANSCRIPT & QUIZ - 4/12) */}
            <div className="lg:col-span-4 flex flex-col gap-4 h-fit overflow-hidden">

              {/* Dynamic Transcript Area - Compact Fixed Height */}
              <div className="bg-card/80 backdrop-blur-md rounded-3xl p-4 border border-border shadow-xl flex flex-col h-[380px] overflow-hidden relative ring-1 ring-primary/5">
                <div className="flex items-center justify-between mb-2 sticky top-0 bg-card/80 backdrop-blur-md z-10 pb-2">
                  <div className="flex items-center gap-2">
                    <Video className="w-4 h-4 text-primary" />
                    <h3 className="text-[10px] font-bold uppercase tracking-widest text-primary">Live Sync Transcript</h3>
                  </div>
                  {videoTime > 0 && (
                    <span className="text-[10px] font-mono font-bold bg-primary/10 text-primary px-2 py-0.5 rounded-full animate-pulse">
                      Live
                    </span>
                  )}
                </div>

                <div className="space-y-1 overflow-y-auto px-1 custom-scrollbar flex-1 pb-10" ref={transcriptRef}>
                  {parsedTranscript.map((segment, idx) => {
                    const nextTime = parsedTranscript[idx + 1]?.time || 999999;
                    const isActive = videoTime >= segment.time && videoTime < nextTime;
                    return (
                      <div
                        key={idx}
                        onClick={() => handleJumpToTime(segment.time)}
                        className={`transition-all duration-200 p-2 px-3 rounded-xl cursor-pointer border-l-4 group/msg ${isActive
                          ? 'bg-primary/10 border-primary shadow-sm scale-[1.01] opacity-100'
                          : 'border-transparent opacity-40 hover:opacity-100 hover:bg-secondary/30'
                          }`}
                      >
                        <div className="flex items-start gap-3">
                          <span className={`text-[10px] font-mono font-bold mt-1.5 min-w-[45px] transition-colors ${isActive ? 'text-primary' : 'text-muted-foreground/30'}`}>
                            {new Date(segment.time * 1000).toISOString().substr(14, 5)}
                          </span>
                          <div className={`text-base leading-snug transition-colors duration-200 flex-1 ${isActive ? 'text-foreground font-bold' : 'text-foreground/70'}`}>
                            <BionicText text={segment.text} enabled={true} />
                          </div>
                          {isActive && (
                            <div className="flex gap-0.5 mt-2 animate-pulse">
                              <div className="w-1 h-3 bg-primary rounded-full" />
                              <div className="w-1.5 h-3 bg-primary rounded-full" />
                            </div>
                          )}
                        </div>
                      </div>
                    );
                  })}
                  {parsedTranscript.length === 0 && (
                    <div className="h-full flex flex-col items-center justify-center opacity-40">
                      <MessageSquare className="w-12 h-12 mb-4 text-primary" />
                      <p className="text-sm font-medium">No transcript available</p>
                    </div>
                  )}
                </div>
                {/* Fade overlays for better aesthetics */}
                <div className="absolute top-12 left-0 w-full h-8 bg-gradient-to-b from-card/80 to-transparent pointer-events-none z-10" />
                <div className="absolute bottom-0 left-0 w-full h-12 bg-gradient-to-t from-card/80 to-transparent pointer-events-none z-10" />
              </div>

              {/* Quiz Card - Auto height to keep sections short */}
              <div className="bg-card rounded-3xl p-5 border border-border shadow-xl h-fit min-h-[300px] overflow-y-auto custom-scrollbar ring-1 ring-green-500/5">
                <div className="flex items-center justify-between mb-6">
                  <div className="flex items-center gap-3">
                    <div className="p-2.5 bg-green-500/10 rounded-2xl text-green-600 shadow-sm border border-green-500/10">
                      <MessageSquare className="w-5 h-5" />
                    </div>
                    <div>
                      <h3 className="font-bold text-foreground text-sm">Knowledge Check</h3>
                      <p className="text-[10px] uppercase font-bold text-muted-foreground tracking-tighter opacity-60">Master the topic</p>
                    </div>
                  </div>
                  <div className="h-2 w-12 bg-secondary rounded-full overflow-hidden">
                    <div className="h-full bg-green-500" style={{ width: `${((activeQuestionIndex + 1) / quizQuestions.length) * 100}%` }} />
                  </div>
                </div>

                <div className="space-y-6">
                  {quizQuestions.length > 0 ? quizQuestions.map((q, qIndex) => {
                    if (qIndex !== activeQuestionIndex) return null;
                    const userAnswer = userAnswers[qIndex];
                    const isAnswered = userAnswer !== undefined;

                    return (
                      <div key={qIndex} className="animate-in fade-in slide-in-from-right-8 duration-500">
                        <p className="font-bold text-foreground mb-4 text-lg leading-tight">
                          <span className="text-primary mr-1 opacity-50">Q.</span>
                          {q.question}
                        </p>
                        <div className="grid grid-cols-1 gap-3">
                          {q.options.map((option, oIndex) => {
                            let buttonClass = `w-full p-5 rounded-[1.5rem] border-2 text-[15px] font-bold transition-all duration-300 flex items-center justify-between group relative overflow-hidden `;

                            if (isAnswered) {
                              if (oIndex === q.correct) buttonClass += "bg-green-100 border-green-500 text-green-800 ring-4 ring-green-500/10 shadow-md ";
                              else if (oIndex === userAnswer) buttonClass += "bg-red-50 border-red-300 text-red-700 opacity-60 ";
                              else buttonClass += "bg-muted/20 border-transparent opacity-20 grayscale ";
                            } else {
                              buttonClass += "bg-card border-border/50 text-foreground/70 hover:border-primary/40 hover:bg-secondary/20 hover:shadow-md hover:-translate-y-0.5 active:scale-[0.98] ";
                            }

                            return (
                              <button key={oIndex} disabled={isAnswered} onClick={() => handleQuizOptionClick(qIndex, oIndex)} className={buttonClass}>
                                <span className="relative z-10">{option}</span>
                                {isAnswered && oIndex === q.correct && (
                                  <div className="bg-green-500 text-white p-1 rounded-full"><ChevronRight className="w-3 h-3" /></div>
                                )}
                              </button>
                            );
                          })}
                        </div>
                      </div>
                    );
                  }) : (
                    <div className="text-center py-10 opacity-30 italic text-sm">No quiz for this section</div>
                  )}
                </div>
              </div>

              {/* Action Buttons - Compact Section */}
              <div className="flex gap-4">
                <Button
                  variant="outline"
                  className={`flex-1 h-14 rounded-2xl flex items-center justify-center gap-2 border-2 transition-all group ${showQuickSummary ? 'bg-blue-500/10 border-blue-500' : 'border-transparent hover:border-blue-500/20 hover:bg-blue-500/5'}`}
                  onClick={() => {
                    setShowQuickSummary(!showQuickSummary);
                    setShowVideo(false);
                  }}
                >
                  <div className={`p-2 rounded-lg transition-colors ${showQuickSummary ? 'bg-blue-500/20 text-blue-600' : 'bg-blue-500/10 text-blue-600 group-hover:bg-blue-500/20'}`}>
                    <Book className="w-4 h-4" />
                  </div>
                  <span className="font-bold text-xs uppercase tracking-widest text-foreground/70">
                    {showQuickSummary ? "Exit Summary" : "Quick Summary"}
                  </span>
                </Button>

                <Button
                  variant="outline"
                  className="flex-1 h-14 rounded-2xl flex items-center justify-center gap-2 border-2 border-transparent hover:border-purple-500/20 hover:bg-purple-500/5 transition-all group"
                  onClick={() => setShowVideo(true)}
                  disabled={!generatedVideo && !youtubeUrl}
                >
                  <div className="p-2 bg-purple-500/10 rounded-lg text-purple-600 group-hover:bg-purple-500/20 transition-colors">
                    <Video className="w-4 h-4" />
                  </div>
                  <span className="font-bold text-xs uppercase tracking-widest text-foreground/70">Watch</span>
                </Button>
              </div>

              {/* Summary View Overlay */}
              {showQuickSummary && (
                <div className="fixed inset-0 z-[100] bg-background/60 backdrop-blur-2xl animate-in fade-in zoom-in-95 duration-500 flex items-center justify-center p-4 md:p-10">
                  <div className="bg-card/90 w-full max-w-6xl max-h-[90vh] rounded-[3rem] border border-white/20 shadow-[0_32px_128px_-16px_rgba(0,0,0,0.3)] overflow-hidden flex flex-col relative">
                    {/* Decorative Elements */}
                    <div className="absolute top-0 left-0 w-64 h-64 bg-primary/10 rounded-full blur-[100px] -ml-32 -mt-32" />
                    <div className="absolute bottom-0 right-0 w-64 h-64 bg-purple-500/10 rounded-full blur-[100px] -mr-32 -mb-32" />

                    <div className="p-10 border-b border-border/50 flex items-center justify-between relative z-10 bg-gradient-to-b from-card/50 to-transparent">
                      <div>
                        <div className="flex items-center gap-2 mb-2">
                          <div className="p-1.5 bg-primary/20 rounded-lg text-primary">
                            <Book className="w-5 h-5" />
                          </div>
                          <span className="text-xs font-black uppercase tracking-[0.2em] text-primary">Consolidated Wisdom</span>
                        </div>
                        <h3 className="text-4xl md:text-5xl font-black text-foreground tracking-tight leading-tight">Mastery Summary</h3>
                      </div>
                      <Button
                        variant="outline"
                        className="rounded-2xl w-14 h-14 p-0 bg-background/50 border-border/50 hover:bg-background hover:border-primary transition-all shadow-sm"
                        onClick={() => setShowQuickSummary(false)}
                      >
                        <ArrowLeft className="w-6 h-6" />
                      </Button>
                    </div>

                    <div className="flex-1 overflow-y-auto p-10 relative z-10 custom-scrollbar">
                      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
                        {slides.map((slide, idx) => {
                          const pastelColors = [
                            { bg: 'bg-[#F0F7FF]', border: 'border-blue-200', text: 'text-blue-700', iconBg: 'bg-blue-100', accent: 'bg-blue-400' },
                            { bg: 'bg-[#FDF2F8]', border: 'border-pink-200', text: 'text-pink-700', iconBg: 'bg-pink-100', accent: 'bg-pink-400' },
                            { bg: 'bg-[#F0FDF4]', border: 'border-green-200', text: 'text-green-700', iconBg: 'bg-green-100', accent: 'bg-green-400' },
                            { bg: 'bg-[#FFFBEB]', border: 'border-amber-200', text: 'text-amber-700', iconBg: 'bg-amber-100', accent: 'bg-amber-400' },
                            { bg: 'bg-[#FAF5FF]', border: 'border-purple-200', text: 'text-purple-700', iconBg: 'bg-purple-100', accent: 'bg-purple-400' },
                            { bg: 'bg-[#F5F3FF]', border: 'border-indigo-200', text: 'text-indigo-700', iconBg: 'bg-indigo-100', accent: 'bg-indigo-400' },
                          ];
                          const color = pastelColors[idx % pastelColors.length];

                          return (
                            <div
                              key={idx}
                              className={`group ${color.bg} hover:brightness-[0.98] transition-all duration-500 p-8 rounded-[3rem] border-2 ${color.border} hover:shadow-2xl hover:-translate-y-2 flex flex-col relative overflow-hidden`}
                            >
                              <div className={`absolute top-0 right-0 w-32 h-32 ${color.accent} opacity-[0.03] rounded-full -mr-16 -mt-16 group-hover:scale-150 transition-transform duration-700`} />

                              <div className="flex items-center justify-between mb-8">
                                <div className={`w-14 h-14 ${color.iconBg} rounded-2xl flex items-center justify-center font-black ${color.text} text-xl shadow-inner`}>
                                  {(idx + 1).toString().padStart(2, '0')}
                                </div>
                                <div className={`w-12 h-1.5 ${color.accent} opacity-20 rounded-full transition-all group-hover:w-20 group-hover:opacity-40`} />
                              </div>

                              <h4 className={`text-2xl font-black ${color.text} mb-4 leading-tight tracking-tight`}>
                                {slide.title}
                              </h4>

                              <div className="text-foreground/70 leading-relaxed text-[15px] font-medium flex-1">
                                {slide.content.split('\n').map((line, lidx) => (
                                  <p key={lidx} className={line.trim().startsWith('-') || line.trim().match(/^\d\./) ? "mt-3 pl-5 border-l-4 border-black/5 py-1" : "mb-2"}>
                                    {line}
                                  </p>
                                ))}
                              </div>
                            </div>
                          );
                        })}
                      </div>

                      <div className="mt-12 p-10 rounded-[3rem] bg-gradient-to-br from-primary/20 to-purple-500/20 border border-white/20 text-center">
                        <h5 className="text-2xl font-bold text-foreground mb-2">You're ready for the big stage!</h5>
                        <p className="text-muted-foreground text-lg italic">"The beautiful thing about learning is that nobody can take it away from you."</p>
                      </div>
                    </div>

                    <div className="p-8 bg-card/50 backdrop-blur-md border-t border-border/50 flex justify-center sticky bottom-0 z-20">
                      <Button
                        className="px-16 py-8 rounded-[2rem] text-xl font-black shadow-[0_20px_40px_-10px_rgba(var(--primary),0.3)] hover:shadow-[0_25px_50px_-12px_rgba(var(--primary),0.4)] transition-all hover:scale-[1.02] active:scale-[0.98] bg-primary text-primary-foreground"
                        onClick={() => setShowQuickSummary(false)}
                      >
                        I've Got It!
                      </Button>
                    </div>
                  </div>
                </div>
              )}

            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

export default LearnMode;
