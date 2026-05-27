import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { ArrowRight, Sparkles, Wand2 } from 'lucide-react';
import {
  createTask,
  formatTextDraft,
  listEmployees,
  voiceCreateDraft,
} from '../api/client.js';
import VoiceRecorder from '../components/VoiceRecorder.jsx';
import { useToast } from '../components/Toast.jsx';

const PRIORITIES = ['low', 'medium', 'high', 'urgent'];

export default function CreateTask() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const toast = useToast();
  const [employees, setEmployees] = useState([]);
  const [busy, setBusy] = useState(false);
  const [stage, setStage] = useState(null);
  const [text, setText] = useState('');
  const [draft, setDraft] = useState(null);

  useEffect(() => {
    listEmployees().then(setEmployees);
  }, []);

  const hydrate = (d) => {
    setDraft({
      title: d.title || '',
      description: d.description || '',
      deadline: d.deadline ? d.deadline.slice(0, 16) : '',
      priority: d.priority || 'medium',
      location: d.location || '',
      language: d.language || 'hi',
      formatted_letter: d.formatted_letter || '',
      assigned_to: '',
      transcript: d.transcript || '',
      missing_fields: d.missing_fields || [],
      language_fallback: d.language_fallback,
    });
  };

  const handleAudio = async (blob) => {
    setBusy(true);
    try {
      setStage('uploading');
      const d = await voiceCreateDraft(blob);
      setStage('formatting');
      hydrate(d);
    } catch (err) {
      toast.show(err.response?.data?.detail?.message || 'Voice failed', 'error');
    } finally {
      setBusy(false);
      setStage(null);
    }
  };

  const handleFormatText = async () => {
    if (!text.trim()) return;
    setBusy(true);
    try {
      const d = await formatTextDraft(text);
      hydrate(d);
    } catch (err) {
      toast.show(err.response?.data?.detail?.message || 'Failed', 'error');
    } finally {
      setBusy(false);
    }
  };

  const handleConfirm = async (e) => {
    e.preventDefault();
    if (!draft.assigned_to) {
      toast.show(t('task.selectAssignee'), 'error');
      return;
    }
    setBusy(true);
    try {
      const created = await createTask({
        title: draft.title,
        description: draft.description,
        priority: draft.priority,
        deadline: new Date(draft.deadline).toISOString(),
        assigned_to: draft.assigned_to,
        location: draft.location,
        language: draft.language,
        raw_voice_transcript: draft.transcript || '',
        formatted_letter: draft.formatted_letter || '',
      });
      toast.show(t('common.success'), 'success');
      navigate(`/tasks/${created.id}`);
    } catch (err) {
      toast.show(err.response?.data?.detail?.message || 'Save failed', 'error');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-5 max-w-3xl mx-auto">
      <header className="text-center">
        <div className="inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs bg-gov-green-soft text-gov-green-dark">
          <Sparkles size={12} /> AI-powered
        </div>
        <h1 className="text-2xl md:text-3xl font-display text-gov-green-dark mt-2">
          {t('task.newTask')}
        </h1>
        <p className="text-sm text-gov-muted">
          {t('task.voiceCreate')} · {t('task.textCreate')}
        </p>
      </header>

      {!draft && (
        <div className="card relative">
          <div className="rounded-xl border border-gov-border bg-gov-bg/40 p-3 flex flex-col md:flex-row gap-3">
            <textarea
              className="input flex-1 min-h-[140px] resize-y"
              rows={5}
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder='Describe the task or issue (e.g. "Inspect zone 4 by tomorrow 5 PM, priority high")…'
            />
            <div className="flex md:flex-col items-center md:items-stretch gap-2 md:w-44">
              <VoiceRecorder onAudio={handleAudio} disabled={busy} />
              <button
                onClick={handleFormatText}
                disabled={busy || !text.trim()}
                className="btn-outline text-sm"
              >
                <Wand2 size={14} />
                {t('task.review')}
              </button>
            </div>
          </div>

          {busy && (
            <div className="mt-3 text-sm text-gov-muted flex items-center gap-2">
              <span className="inline-block w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              {t('voice.processing')}
              {stage && ` · ${t(`voice.stage.${stage}`)}`}
            </div>
          )}

          <div className="mt-4 grid sm:grid-cols-3 gap-2 text-xs text-gov-muted">
            <Tip icon={Sparkles} title="Hindi or English">
              Auto-detects the language of your input.
            </Tip>
            <Tip icon={Wand2} title="Auto-formats">
              Generates an official government letter.
            </Tip>
            <Tip icon={ArrowRight} title="Edit before saving">
              Review the AI draft, then confirm.
            </Tip>
          </div>
        </div>
      )}

      {draft && (
        <form onSubmit={handleConfirm} className="card space-y-3">
          <h2 className="font-medium flex items-center gap-2">
            <Sparkles size={16} className="text-emerald-600" />
            {t('task.draftTitle')}
          </h2>
          {draft.missing_fields?.length > 0 && (
            <div className="bg-amber-100 text-amber-900 text-sm p-2 rounded">
              Missing: {draft.missing_fields.join(', ')}
            </div>
          )}
          {draft.language_fallback && (
            <div className="bg-amber-50 text-amber-900 text-xs p-2 rounded">
              Language could not be detected confidently — defaulted to English.
            </div>
          )}

          <div>
            <label className="label">{t('task.title')}</label>
            <input
              required
              className="input mt-1"
              value={draft.title}
              onChange={(e) => setDraft({ ...draft, title: e.target.value })}
            />
          </div>

          <div>
            <label className="label">{t('task.description')}</label>
            <textarea
              required
              rows={4}
              className="input mt-1"
              value={draft.description}
              onChange={(e) => setDraft({ ...draft, description: e.target.value })}
            />
          </div>

          <div className="grid md:grid-cols-3 gap-3">
            <div>
              <label className="label">{t('task.deadline')}</label>
              <input
                type="datetime-local"
                required
                className="input mt-1"
                value={draft.deadline}
                onChange={(e) => setDraft({ ...draft, deadline: e.target.value })}
              />
            </div>
            <div>
              <label className="label">{t('task.priority')}</label>
              <select
                className="input mt-1"
                value={draft.priority}
                onChange={(e) => setDraft({ ...draft, priority: e.target.value })}
              >
                {PRIORITIES.map((p) => (
                  <option key={p} value={p}>
                    {p}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="label">{t('task.language')}</label>
              <select
                className="input mt-1"
                value={draft.language}
                onChange={(e) => setDraft({ ...draft, language: e.target.value })}
              >
                <option value="hi">हिन्दी</option>
                <option value="en">English</option>
              </select>
            </div>
          </div>

          <div>
            <label className="label">{t('task.location')}</label>
            <input
              required
              className="input mt-1"
              value={draft.location}
              onChange={(e) => setDraft({ ...draft, location: e.target.value })}
            />
          </div>

          <div>
            <label className="label">{t('task.assignedTo')}</label>
            <select
              required
              className="input mt-1"
              value={draft.assigned_to}
              onChange={(e) => setDraft({ ...draft, assigned_to: e.target.value })}
            >
              <option value="">{t('task.selectAssignee')}</option>
              {employees
                .filter((e) => e.is_active && e.role === 'employee')
                .map((emp) => (
                  <option key={emp.id} value={emp.id}>
                    {emp.name} — {emp.designation}
                  </option>
                ))}
            </select>
          </div>

          {draft.transcript && (
            <details className="text-sm">
              <summary className="cursor-pointer text-gov-muted">
                {t('task.transcript')}
              </summary>
              <pre className="whitespace-pre-wrap text-xs mt-2 bg-gov-bg p-2 rounded">
                {draft.transcript}
              </pre>
            </details>
          )}

          {draft.formatted_letter && (
            <details className="text-sm" open>
              <summary className="cursor-pointer text-gov-muted">
                {t('task.letter')}
              </summary>
              <pre className="whitespace-pre-wrap text-xs mt-2 bg-gov-panel p-3 rounded ring-1 ring-gov-border">
                {draft.formatted_letter}
              </pre>
            </details>
          )}

          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setDraft(null)} className="btn-outline">
              {t('common.cancel')}
            </button>
            <button disabled={busy} className="btn-primary">
              {t('task.save')}
            </button>
          </div>
        </form>
      )}
    </div>
  );
}

function Tip({ icon: Icon, title, children }) {
  return (
    <div className="rounded-lg border border-gov-border bg-gov-panel p-3 flex gap-2">
      <Icon size={14} className="text-emerald-700 mt-0.5" />
      <div>
        <div className="text-[12px] font-medium text-gov-text">{title}</div>
        <div className="leading-snug">{children}</div>
      </div>
    </div>
  );
}
