
import { useState, useEffect, useRef } from 'react';
import { useVoiceControl } from '@/hooks/useVoiceControl';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';

interface Question {
  id: number;
  text: string;
  options: Record<string, string>;
}

interface ExamPlayerProps {
  questions: Question[];
  onComplete: (answers: Record<number, string>) => void;
}

export function ExamPlayer({ questions, onComplete }: ExamPlayerProps) {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [status, setStatus] = useState<'IDLE' | 'READING' | 'LISTENING'>('IDLE');
  
  const currentQuestion = questions[currentIndex];
  
  const { startListening, speak } = useVoiceControl({
      'option a': () => selectOption('A'),
      'option b': () => selectOption('B'),
      'option c': () => selectOption('C'),
      'option d': () => selectOption('D'),
      'next': () => nextQuestion(),
      'repeat': () => readQuestion(),
      'confirm': () => submitExam(),
  });

  // Read question automatically on mount or index change
  useEffect(() => {
    readQuestion();
  }, [currentIndex]);

  const readQuestion = () => {
    setStatus('READING');
    const q = currentQuestion;
    if (!q) return;

    const text = `Question ${currentIndex + 1}. ${q.text}. Option A: ${q.options['A']}. Option B: ${q.options['B']}. Option C: ${q.options['C']}. Option D: ${q.options['D']}`;
    
    speak(text, () => {
        setStatus('LISTENING');
        startListening(); // Auto-listen after reading
    });
  };

  const selectOption = (opt: string) => {
    setAnswers(prev => ({ ...prev, [currentQuestion.id]: opt }));
    speak(`Selected Option ${opt}. Say Next to continue or select another option.`);
  };

  const nextQuestion = () => {
    if (currentIndex < questions.length - 1) {
      setCurrentIndex(prev => prev + 1);
    } else {
      speak("You are at the last question. Say Confirm to finish.");
    }
  };

  const submitExam = () => {
     speak("Submitting your exam. Thank you.");
     onComplete(answers);
  };

  // Keyboard support as fallback
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
        const key = e.key.toUpperCase();
        if (['A', 'B', 'C', 'D'].includes(key)) selectOption(key);
        if (key === 'N') nextQuestion();
        if (key === 'R') readQuestion();
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [currentIndex]); // Re-bind on index change for context

  return (
    <div className="min-h-screen bg-black text-yellow-400 p-8 flex flex-col items-center justify-center font-mono" tabIndex={0}>
        <div className="fixed top-4 right-4">
            <div className={`w-4 h-4 rounded-full ${status === 'LISTENING' ? 'bg-red-500 animate-pulse' : 'bg-gray-500'}`} />
            <span className="sr-only">{status}</span>
        </div>

        <Card className="w-full max-w-3xl bg-gray-900 border-yellow-500 border-2">
            <CardHeader>
                <CardTitle className="text-3xl">Question {currentIndex + 1} of {questions.length}</CardTitle>
            </CardHeader>
            <CardContent className="space-y-6">
                <p className="text-2xl font-bold">{currentQuestion.text}</p>
                <div className="grid grid-cols-1 gap-4">
                    {Object.entries(currentQuestion.options).map(([key, val]) => (
                        <div 
                            key={key} 
                            className={`p-4 border-2 rounded-lg text-xl cursor-pointer hover:bg-gray-800 ${answers[currentQuestion.id] === key ? 'bg-yellow-900 border-yellow-400' : 'border-gray-600'}`}
                            onClick={() => selectOption(key)}
                        >
                            <span className="font-bold mr-2">{key}:</span> {val}
                        </div>
                    ))}
                </div>
            </CardContent>
        </Card>

        <div className="mt-8 text-sm text-gray-500">
            Voice Commands: "Option A", "Next", "Repeat" | Keyboard: A, B, C, D, N, R
        </div>
    </div>
  );
}
