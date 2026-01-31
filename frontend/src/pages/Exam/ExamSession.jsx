
import React, { useState, useEffect, useRef } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Button } from "@/components/ui/button";
import Logo from "@/components/Logo";
import { Mic, MicOff, Volume2, ArrowRight, RotateCcw, LogOut, CheckCircle2 } from 'lucide-react';
import { toast } from "@/hooks/use-toast";

const ExamSession = () => {
    const location = useLocation();
    const navigate = useNavigate();
    const [examData, setExamData] = useState(null);
    const [currentIndex, setCurrentIndex] = useState(0);
    const [msg, setMsg] = useState("Initializing...");
    const [isListening, setIsListening] = useState(false);
    const [isSpeaking, setIsSpeaking] = useState(false);
    const [useBackendVoice, setUseBackendVoice] = useState(false);

    // Voice & State Refs
    const recognitionRef = useRef(null);
    const mediaRecorderRef = useRef(null);
    const audioChunksRef = useRef([]);
    const synth = window.speechSynthesis;
    const examDataRef = useRef(null);
    const indexRef = useRef(0);
    const answersRef = useRef({});
    const shouldListenRef = useRef(false); // Controls if we SHOULD be listening
    const silenceTimerRef = useRef(null);

    const spacePressCountRef = useRef(0);
    const spaceTimerRef = useRef(null);

    useEffect(() => {
        if (location.state && location.state.examData) {
            setExamData(location.state.examData);
            examDataRef.current = location.state.examData;
            startExam();
        } else {
            // Mock Data Fallback
            const mock = {
                questions: [
                    { id: 1, text: "What is the capital of France?", options: { A: "Berlin", B: "Madrid", C: "Paris", D: "Rome" } },
                    { id: 2, text: "Which planet is known as the Red Planet?", options: { A: "Earth", B: "Mars", C: "Jupiter", D: "Saturn" } }
                ]
            };
            setExamData(mock);
            examDataRef.current = mock;
            setTimeout(() => startExam(), 500);
        }

        const handleKeyDown = (e) => {
            // Check for 'Control' -> Repeat
            if (e.key === 'Control') {
                e.preventDefault();
                processCommand('Repeat');
                return;
            }

            // Check for 'Enter' -> Next
            if (e.key === 'Enter') {
                e.preventDefault();
                processCommand('Next');
                return;
            }

            if (e.code === 'Space') {
                e.preventDefault(); // Prevent scrolling

                // Clear existing timer
                if (spaceTimerRef.current) clearTimeout(spaceTimerRef.current);

                spacePressCountRef.current += 1;

                // Set timer to process the presses
                spaceTimerRef.current = setTimeout(() => {
                    const count = spacePressCountRef.current;
                    spacePressCountRef.current = 0; // Reset

                    let selectedOption = null;
                    if (count === 1) selectedOption = 'A';
                    if (count === 2) selectedOption = 'B';
                    if (count === 3) selectedOption = 'C';
                    if (count === 4) selectedOption = 'D';

                    if (selectedOption) {
                        console.log(`Spacebar input: ${count} presses -> Option ${selectedOption}`);
                        processCommand(selectedOption); // Ensure this function is stable
                    } else if (count > 4) {
                        speak("Invalid input. Please press space one to four times.", () => { });
                    }

                }, 1000); // 1.0 second wait time
            }
        };

        window.addEventListener('keydown', handleKeyDown);

        return () => {
            stopListening();
            synth.cancel();
            window.removeEventListener('keydown', handleKeyDown);
            if (spaceTimerRef.current) clearTimeout(spaceTimerRef.current);
        };
    }, []);

    // ... (rest of the file) ...



    // --- TTS HANDLING ---
    const speak = (text, callback) => {
        if (!text) return;

        // Stop any current listening or speaking
        stopListening();
        synth.cancel();
        setIsSpeaking(true);

        const utter = new SpeechSynthesisUtterance(text);
        utter.rate = 1.0; // Slightly faster for better flow
        utter.pitch = 1.0;

        // Safety timeout in case onend never fires (browser bug)
        const estimatedDuration = (text.split(' ').length / 2) * 1000 + 2000;
        const safetyTimeout = setTimeout(() => {
            if (synth.speaking) {
                console.warn("TTS timeout forced.");
                synth.cancel();
                handleSpeakEnd(callback);
            }
        }, estimatedDuration);

        utter.onend = () => {
            clearTimeout(safetyTimeout);
            handleSpeakEnd(callback);
        };

        utter.onerror = (e) => {
            console.error("TTS Error:", e);
            clearTimeout(safetyTimeout);
            handleSpeakEnd(callback);
        };

        try {
            synth.speak(utter);
        } catch (e) {
            console.error("Speech Synthesis failed:", e);
            handleSpeakEnd(callback);
        }
    };

    const handleSpeakEnd = (callback) => {
        setIsSpeaking(false);
        if (callback) callback();
    };

    // --- RECOGNITION HANDLING ---
    const startListening = () => {
        // Check browser support
        if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
            // Fallback to Backend Voice
            if (!useBackendVoice) {
                setUseBackendVoice(true);
                toast({ title: "Switched to Server Voice", description: "Browser not supported. Using server-side recognition." });
            }
            startBackendRecording();
            return;
        }

        // Prevent multiple instances
        if (recognitionRef.current && isListening) return;

        try {
            const Recognition = window.webkitSpeechRecognition || window.SpeechRecognition;
            const recognition = new Recognition();
            recognition.continuous = false;
            recognition.interimResults = true;
            recognition.lang = 'en-US';

            recognition.onstart = () => {
                console.log("Recognition started");
                setIsListening(true);
                shouldListenRef.current = true;
            };

            recognition.onend = () => {
                console.log("Recognition ended");
                setIsListening(false);
                // If we should still be listening (question active), restart
                if (shouldListenRef.current && !synth.speaking && !useBackendVoice) {
                    // Small delay to prevent CPU thrashing
                    setTimeout(() => {
                        if (shouldListenRef.current) startListening();
                    }, 300);
                }
            };

            recognition.onresult = (event) => {
                // Handle interim results vs final results
                let finalTranscript = '';
                for (let i = event.resultIndex; i < event.results.length; ++i) {
                    if (event.results[i].isFinal) {
                        finalTranscript += event.results[i][0].transcript;
                    }
                }

                if (finalTranscript) {
                    console.log("Heard Final:", finalTranscript);
                    processCommand(finalTranscript);
                }
            };

            recognition.onerror = (event) => {
                console.warn("Speech recognition error", event.error);
                setIsListening(false);
                if (event.error === 'not-allowed') {
                    shouldListenRef.current = false;
                    toast({ title: "Microphone Blocked", description: "Please allow microphone access.", variant: "destructive" });
                }
                // If no-speech error, loop handles restart
            };

            recognitionRef.current = recognition;
            recognition.start();

        } catch (e) {
            console.error("Start listening failed:", e);
        }
    };

    const startBackendRecording = async () => {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            const mediaRecorder = new MediaRecorder(stream);
            mediaRecorderRef.current = mediaRecorder;
            audioChunksRef.current = [];

            mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    audioChunksRef.current.push(event.data);
                }
            };

            mediaRecorder.onstop = async () => {
                setIsListening(false);
                const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
                await sendAudioToBackend(audioBlob);
            };

            mediaRecorder.start();
            setIsListening(true);
            shouldListenRef.current = true;
        } catch (err) {
            console.error("Microphone access denied:", err);
            toast({ title: "Error", description: "Microphone access denied for server voice.", variant: "destructive" });
        }
    };

    const stopListening = () => {
        shouldListenRef.current = false;

        // Browser STT
        if (recognitionRef.current) {
            try {
                recognitionRef.current.stop();
            } catch (e) { }
            recognitionRef.current = null;
        }

        // Backend STT
        if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
            mediaRecorderRef.current.stop();
            // Stop tracks
            mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
        }

        setIsListening(false);
    };

    const sendAudioToBackend = async (blob) => {
        const formData = new FormData();
        formData.append('file', blob, 'recording.wav');

        try {
            toast({ title: "Processing...", description: "Recognizing voice..." });
            const response = await fetch('http://localhost:8000/api/exam/transcribe', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) throw new Error('Transcription failed');

            const data = await response.json();
            if (data.text) {
                console.log("Backend Heard:", data.text);
                processCommand(data.text);
            } else {
                speak("I didn't hear anything.", () => { });
            }
        } catch (error) {
            console.error(error);
            speak("Error connecting to server.", () => { });
        }
    };

    const toggleListening = () => {
        if (isListening) {
            stopListening();
        } else {
            startListening();
        }
    };

    // --- LOGIC ---
    // Lock to prevent command flooding
    const processingRef = useRef(false);

    // --- LOGIC ---
    const startExam = () => {
        speak("Welcome to the Audio Exam. Press Spacebar correct number of times to select options. For example, press once for A, twice for B. Say Start to begin.", () => {
            startListening();
        });
    };

    const readQuestion = (index) => {
        const q = examDataRef.current?.questions[index];
        if (!q) return;

        // Clean text for speech
        let text = `Question ${index + 1}. ${q.text}. `;
        Object.keys(q.options).forEach(key => {
            if (q.options[key]) {
                text += `Option ${key}. ${q.options[key]}. `;
            }
        });

        setMsg(`Q${q.id}: ${q.text}`);
        speak(text, () => startListening());
    };

    const processCommand = (command) => {
        // Simple debounce/lock
        if (processingRef.current) return;
        processingRef.current = true;
        setTimeout(() => { processingRef.current = false; }, 1500);

        command = command.toLowerCase().trim();
        if (!command) return;

        // Stop listening temporarily
        shouldListenRef.current = false;
        if (recognitionRef.current) recognitionRef.current.stop();

        const currentQ = examDataRef.current?.questions[indexRef.current];

        // --- Navigation ---
        if (command.includes('start')) { readQuestion(0); return; }

        if (command.includes('repeat') || command === 'again') {
            readQuestion(indexRef.current);
            return;
        }

        if (command.includes('next') || command.includes('skip') || command === 'forward') {
            handleNext();
            return;
        }

        // --- Answers ---
        let selected = null;
        if (command === 'a' || command.includes('option a') || command.includes('alpha')) selected = 'A';
        else if (command === 'b' || command.includes('option b') || command.includes('bravo')) selected = 'B';
        else if (command === 'c' || command.includes('option c') || command.includes('charlie')) selected = 'C';
        else if (command === 'd' || command.includes('option d') || command.includes('delta')) selected = 'D';

        if (selected) {
            answersRef.current[currentQ.id] = selected;
            // Force re-render
            setExamData({ ...examDataRef.current });

            // UPDATED: Confirm and ask for next action
            speak(`You selected Option ${selected}. Press Enter or say Next for the next question.`, () => {
                // We keep listening for "Next" command
                startListening();
            });
            return;
        }

        if (command.includes('submit') || command.includes('finish') || command.includes('end exam')) {
            speak("Exam finished. Returning to home.", () => navigate('/'));
            return;
        }

        // Only speak error if it wasn't a recognized command and we really didn't catch it
        // and we aren't in the middle of another action.
        speak("I didn't catch that. Please repeat.", () => startListening());
    };

    const handleNext = () => {
        if (indexRef.current < examDataRef.current.questions.length - 1) {
            indexRef.current++;
            setCurrentIndex(indexRef.current);
            readQuestion(indexRef.current);
        } else {
            speak("End of questions. Say Submit to finish.", () => startListening());
        }
    };

    // --- UI RENDER ---
    const currentQuestion = examData?.questions[currentIndex];

    // Calculate progress
    const progress = examData?.questions?.length
        ? ((currentIndex + 1) / examData.questions.length) * 100
        : 0;

    return (
        <div className="min-h-screen bg-slate-50 text-slate-900 font-sans flex flex-col">
            {/* Navbar */}
            <nav className="bg-white border-b border-slate-200 h-16 flex items-center justify-between px-4 lg:px-8 sticky top-0 z-50">
                <Logo />
                <div className="flex items-center gap-4">
                    <div className={`hidden md:flex items-center gap-2 text-sm font-medium px-3 py-1 rounded-full ${isListening ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-500'}`}>
                        {isListening ? <Mic className="w-4 h-4 animate-pulse" /> : <MicOff className="w-4 h-4" />}
                        {isListening ? "Listening Active" : "Mic Standby"}
                    </div>
                    <Button variant="outline" size="sm" onClick={() => navigate('/')} className="text-red-500 hover:text-red-600 hover:bg-red-50">
                        <LogOut className="w-4 h-4 mr-2" />
                        Exit
                    </Button>
                </div>
            </nav>

            <main className="flex-1 container mx-auto px-4 py-8 max-w-5xl flex flex-col items-center">

                {/* Dynamic Status Pill */}
                <button
                    onClick={toggleListening}
                    className={`
                        mb-8 flex items-center gap-3 px-8 py-4 rounded-full text-lg font-semibold shadow-lg transition-all duration-300 hover:scale-105 active:scale-95 border-2
                        ${isSpeaking
                            ? 'bg-blue-600 text-white shadow-blue-200 cursor-not-allowed border-blue-400'
                            : isListening
                                ? 'bg-green-600 text-white shadow-green-200 animate-pulse-subtle border-green-400'
                                : 'bg-black text-white shadow-lg border-white/20 hover:bg-slate-900'}
                    `}
                    disabled={isSpeaking}
                >
                    {isSpeaking ? (
                        <><Volume2 className="w-6 h-6 animate-bounce" /> Speaking...</>
                    ) : isListening ? (
                        <><Mic className="w-6 h-6" /> Listening (Tap to Stop)</>
                    ) : (
                        <><MicOff className="w-6 h-6" /> Tap to Speak</>
                    )}
                </button>

                {/* Main Card */}
                <div className="w-full bg-white rounded-3xl shadow-xl border border-slate-100 overflow-hidden relative">
                    {/* Progress Bar */}
                    <div className="h-2 bg-slate-100 w-full">
                        <div
                            className="h-full bg-blue-600 transition-all duration-700 ease-out"
                            style={{ width: `${progress}%` }}
                        />
                    </div>

                    <div className="p-8 md:p-12">
                        <div className="flex justify-between items-center mb-6">
                            <span className="text-sm font-bold tracking-wider text-slate-400 uppercase">
                                Question {currentIndex + 1} / {examData?.questions?.length || 0}
                            </span>
                            <span className="bg-blue-50 text-blue-700 px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider">
                                10 Points
                            </span>
                        </div>

                        {/* Question Text */}
                        <div className="min-h-[120px] flex items-center mb-8">
                            <h2 className="text-2xl md:text-4xl font-bold leading-tight text-slate-800">
                                {currentQuestion?.text || "Loading..."}
                            </h2>
                        </div>

                        {/* Options Grid */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            {['A', 'B', 'C', 'D'].map((opt) => (
                                <button
                                    key={opt}
                                    onClick={() => processCommand(opt)}
                                    className={`
                                        group relative p-6 rounded-2xl border-2 text-left transition-all duration-200
                                        hover:border-blue-400 hover:bg-blue-50/50
                                        ${answersRef.current[currentQuestion?.id] === opt
                                            ? 'border-blue-600 bg-blue-50 shadow-md ring-2 ring-blue-100'
                                            : 'border-slate-100 bg-slate-50 text-slate-600'}
                                    `}
                                >
                                    <div className="flex items-center gap-4">
                                        <span className={`
                                            w-10 h-10 rounded-xl flex items-center justify-center text-lg font-bold transition-colors
                                            ${answersRef.current[currentQuestion?.id] === opt
                                                ? 'bg-blue-600 text-white'
                                                : 'bg-white text-slate-400 group-hover:bg-blue-200 group-hover:text-blue-700 shadow-sm'}
                                        `}>
                                            {opt}
                                        </span>
                                        <span className={`text-lg font-medium ${!currentQuestion?.options[opt] && 'text-slate-300 italic'}`}>
                                            {currentQuestion?.options[opt] || "No option text"}
                                        </span>

                                        {answersRef.current[currentQuestion?.id] === opt && (
                                            <CheckCircle2 className="w-6 h-6 text-blue-600 ml-auto" />
                                        )}
                                    </div>
                                </button>
                            ))}
                        </div>
                    </div>
                </div>

                {/* Footer Controls */}
                <div className="sticky bottom-0 w-full bg-slate-50 border-t border-slate-200 p-4 mt-8 flex justify-between items-center z-40 rounded-t-xl">
                    <Button
                        variant="default"
                        size="lg"
                        className="bg-black hover:bg-slate-900 text-white shadow-lg border-2 border-slate-200"
                        onClick={() => processCommand('Repeat')}
                    >
                        <RotateCcw className="mr-2 h-5 w-5" /> Repeat (Ctrl)
                    </Button>

                    <Button
                        variant="default"
                        size="lg"
                        className="bg-black hover:bg-slate-900 text-white px-8 rounded-full shadow-lg hover:shadow-xl transition-all border-2 border-slate-200"
                        onClick={() => processCommand('Next')}
                    >
                        Next Question (Enter) <ArrowRight className="ml-2 h-5 w-5" />
                    </Button>
                </div>

            </main>
        </div>
    );
};

export default ExamSession;
