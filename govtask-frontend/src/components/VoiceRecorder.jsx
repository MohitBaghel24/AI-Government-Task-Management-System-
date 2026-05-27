import { useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Mic, Square } from 'lucide-react';

export default function VoiceRecorder({ onAudio, disabled, label }) {
  const { t } = useTranslation();
  const [recording, setRecording] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const mediaRef = useRef(null);
  const chunksRef = useRef([]);
  const intervalRef = useRef(null);

  useEffect(() => () => clearInterval(intervalRef.current), []);

  const start = async () => {
    if (!navigator.mediaDevices?.getUserMedia) {
      alert('Browser does not support microphone access');
      return;
    }
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    chunksRef.current = [];
    const recorder = new MediaRecorder(stream);
    recorder.ondataavailable = (e) => chunksRef.current.push(e.data);
    recorder.onstop = () => {
      stream.getTracks().forEach((t) => t.stop());
      const blob = new Blob(chunksRef.current, { type: 'audio/webm' });
      onAudio?.(blob);
    };
    recorder.start();
    mediaRef.current = recorder;
    setRecording(true);
    setSeconds(0);
    intervalRef.current = setInterval(() => setSeconds((s) => s + 1), 1000);
  };

  const stop = () => {
    if (mediaRef.current && recording) {
      mediaRef.current.stop();
      clearInterval(intervalRef.current);
      setRecording(false);
    }
  };

  return (
    <button
      type="button"
      disabled={disabled}
      onClick={recording ? stop : start}
      className={`btn ${recording ? 'bg-gov-urgent text-white pulse-mic' : 'btn-primary'} disabled:opacity-50`}
    >
      {recording ? (
        <>
          <Square size={16} />
          {t('voice.stop')} · {seconds}s
        </>
      ) : (
        <>
          <Mic size={16} />
          {label || t('voice.start')}
        </>
      )}
    </button>
  );
}
