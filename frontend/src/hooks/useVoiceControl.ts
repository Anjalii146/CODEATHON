import { useState, useEffect, useCallback } from 'react';

type VoiceCommands = {
  [key: string]: () => void;
};

export function useVoiceControl(commands: VoiceCommands) {
  const [isListening, setIsListening] = useState(false);
  const [lastTranscript, setLastTranscript] = useState('');
  const [supported, setSupported] = useState(false);

  useEffect(() => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      setSupported(true);
    }
  }, []);

  const startListening = useCallback(() => {
    if (!supported) return;

    // @ts-ignore
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();

    recognition.continuous = false; // Single command mode usually better to avoid noise
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onstart = () => setIsListening(true);
    recognition.onend = () => setIsListening(false);

    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript.toLowerCase().trim();
      setLastTranscript(transcript);
      console.log('Heard:', transcript);

      // Simple keyword matching
      for (const [command, action] of Object.entries(commands)) {
        if (transcript.includes(command.toLowerCase())) {
            action();
            break;
        }
      }
    };

    recognition.start();
  }, [supported, commands]);

  const speak = (text: string, onEnd?: () => void) => {
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.9; // Slightly slower for clarity
    if (onEnd) utterance.onend = onEnd;
    window.speechSynthesis.speak(utterance);
  };

  return { isListening, lastTranscript, startListening, speak, supported };
}
