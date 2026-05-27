import { useEffect, useMemo, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  Calendar,
  Camera,
  ChevronLeft,
  Download,
  Edit2,
  FileText,
  Image as ImageIcon,
  MapPin,
  Mic,
  PauseCircle,
  Pencil,
  Play,
  Save,
  Square,
  Trash2,
  Upload,
  X,
} from 'lucide-react';
import {
  cancelTask,
  editTask,
  getTask,
  letterPdfUrl,
  listEmployees,
  listProofs,
  patchTaskStatus,
  taskTimeline,
  uploadProof,
} from '../api/client.js';
import { useAuth } from '../store/auth.js';
import { useToast } from '../components/Toast.jsx';
import PriorityBadge from '../components/PriorityBadge.jsx';
import StatusBadge from '../components/StatusBadge.jsx';
import VoiceRecorder from '../components/VoiceRecorder.jsx';
import { SkeletonCard } from '../components/Skeleton.jsx';

const ALLOWED = {
  pending: ['in_progress', 'cancelled'],
  in_progress: ['completed', 'delayed', 'cancelled'],
  delayed: ['in_progress', 'completed', 'cancelled'],
  completed: [],
  cancelled: [],
};

const PRIORITIES = ['low', 'medium', 'high', 'urgent'];

export default function TaskDetail() {
  const { id } = useParams();
  const { t } = useTranslation();
  const { user } = useAuth();
  const navigate = useNavigate();
  const toast = useToast();

  const [task, setTask] = useState(null);
  const [proofs, setProofs] = useState([]);
  const [timeline, setTimeline] = useState([]);
  const [employees, setEmployees] = useState([]);
  const [editing, setEditing] = useState(false);
  const [edit, setEdit] = useState({});

  // status update form
  const [updateMsg, setUpdateMsg] = useState('');
  const [voiceNote, setVoiceNote] = useState(null);

  // proof upload
  const [caption, setCaption] = useState('');
  const [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [lightbox, setLightbox] = useState(null);

  const refresh = async () => {
    const [t1, p, tl] = await Promise.all([
      getTask(id),
      listProofs(id),
      taskTimeline(id).catch(() => []),
    ]);
    setTask(t1);
    setProofs(p);
    setTimeline(tl);
    setEdit({
      title: t1.title,
      description: t1.description,
      priority: t1.priority,
      location: t1.location,
      deadline: t1.deadline ? t1.deadline.slice(0, 16) : '',
      assigned_to: t1.assigned_to,
    });
  };

  useEffect(() => {
    refresh();
  }, [id]);

  const isDfo = user?.role === 'dfo' || user?.role === 'super_admin';
  const isAssignee = user?.id === task?.assigned_to;

  useEffect(() => {
    if (isDfo && editing) listEmployees().then(setEmployees);
  }, [isDfo, editing]);

  const allowedTransitions = useMemo(
    () => (task ? ALLOWED[task.status] || [] : []),
    [task]
  );

  if (!task) {
    return (
      <div className="space-y-3">
        <SkeletonCard />
        <SkeletonCard />
      </div>
    );
  }

  const handleStatus = async (target) => {
    if (!updateMsg.trim()) {
      toast.show('Add an update message', 'error');
      return;
    }
    setBusy(true);
    try {
      await patchTaskStatus({
        id,
        status: target,
        message: updateMsg,
        voiceNote,
      });
      setUpdateMsg('');
      setVoiceNote(null);
      await refresh();
      toast.show(t('common.success'), 'success');
    } catch (err) {
      toast.show(err.response?.data?.detail?.message || 'Failed', 'error');
    } finally {
      setBusy(false);
    }
  };

  const handleCancelTask = async () => {
    if (!confirm('Cancel task?')) return;
    setBusy(true);
    try {
      await cancelTask(id);
      navigate('/tasks');
    } finally {
      setBusy(false);
    }
  };

  const handleSaveEdits = async (e) => {
    e.preventDefault();
    setBusy(true);
    try {
      await editTask(id, {
        ...edit,
        deadline: edit.deadline ? new Date(edit.deadline).toISOString() : undefined,
      });
      setEditing(false);
      await refresh();
      toast.show(t('common.success'), 'success');
    } catch (err) {
      toast.show(err.response?.data?.detail?.message || 'Failed', 'error');
    } finally {
      setBusy(false);
    }
  };

  const handleUploadProof = async (e) => {
    e.preventDefault();
    if (!file || !caption.trim()) return;
    setBusy(true);
    try {
      await uploadProof({ taskId: id, caption, file });
      setCaption('');
      setFile(null);
      await refresh();
      toast.show(t('common.success'), 'success');
    } catch (err) {
      toast.show(err.response?.data?.detail?.message || 'Failed', 'error');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-5">
      <button
        onClick={() => navigate(-1)}
        className="text-sm text-gov-muted hover:text-gov-green-dark inline-flex items-center gap-1"
      >
        <ChevronLeft size={14} /> {t('common.back')}
      </button>

      {/* Header card */}
      <div className="card relative">
        <div className="flex items-center justify-between flex-wrap gap-2 mb-2">
          <span className="font-mono text-sm text-gov-muted">{task.task_id}</span>
          <div className="flex flex-wrap items-center gap-2">
            <PriorityBadge value={task.priority} />
            <StatusBadge value={task.status} />
          </div>
        </div>

        {!editing ? (
          <>
            <h1 className="text-2xl font-semibold leading-snug">{task.title}</h1>
            <p className="whitespace-pre-line text-sm mt-2 text-gov-text/90">
              {task.description}
            </p>
            <dl className="grid grid-cols-2 md:grid-cols-3 gap-3 text-sm mt-4">
              <Field label={t('task.deadline')} icon={Calendar}>
                {new Date(task.deadline).toLocaleString(undefined, {
                  day: '2-digit',
                  month: 'short',
                  year: 'numeric',
                  hour: '2-digit',
                  minute: '2-digit',
                })}
              </Field>
              <Field label={t('task.assignedTo')}>{task.assigned_to_name}</Field>
              <Field label={t('task.location')} icon={MapPin}>
                {task.location}
              </Field>
              <Field label={t('task.language')}>
                {task.language === 'hi' ? 'हिन्दी' : 'English'}
              </Field>
            </dl>

            <div className="flex flex-wrap gap-2 mt-4">
              {isDfo && (
                <a
                  href={letterPdfUrl(id)}
                  target="_blank"
                  rel="noreferrer"
                  className="btn-outline text-sm"
                >
                  <Download size={14} />
                  {t('task.downloadPdf')}
                </a>
              )}
              {isDfo && task.status !== 'completed' && task.status !== 'cancelled' && (
                <button onClick={() => setEditing(true)} className="btn-outline text-sm">
                  <Pencil size={14} />
                  {t('task.edit')}
                </button>
              )}
              {isDfo && task.status !== 'cancelled' && task.status !== 'completed' && (
                <button
                  onClick={handleCancelTask}
                  className="btn-ghost text-sm text-red-700"
                  disabled={busy}
                >
                  <Trash2 size={14} />
                  {t('task.cancel')}
                </button>
              )}
            </div>
          </>
        ) : (
          <form onSubmit={handleSaveEdits} className="space-y-3">
            <div>
              <label className="label">{t('task.title')}</label>
              <input
                required
                className="input mt-1"
                value={edit.title}
                onChange={(e) => setEdit({ ...edit, title: e.target.value })}
              />
            </div>
            <div>
              <label className="label">{t('task.description')}</label>
              <textarea
                required
                rows={4}
                className="input mt-1"
                value={edit.description}
                onChange={(e) => setEdit({ ...edit, description: e.target.value })}
              />
            </div>
            <div className="grid md:grid-cols-3 gap-3">
              <div>
                <label className="label">{t('task.deadline')}</label>
                <input
                  type="datetime-local"
                  required
                  className="input mt-1"
                  value={edit.deadline}
                  onChange={(e) => setEdit({ ...edit, deadline: e.target.value })}
                />
              </div>
              <div>
                <label className="label">{t('task.priority')}</label>
                <select
                  className="input mt-1"
                  value={edit.priority}
                  onChange={(e) => setEdit({ ...edit, priority: e.target.value })}
                >
                  {PRIORITIES.map((p) => (
                    <option key={p} value={p}>
                      {p}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="label">{t('task.location')}</label>
                <input
                  required
                  className="input mt-1"
                  value={edit.location}
                  onChange={(e) => setEdit({ ...edit, location: e.target.value })}
                />
              </div>
            </div>
            <div>
              <label className="label">{t('task.assignedTo')}</label>
              <select
                className="input mt-1"
                value={edit.assigned_to}
                onChange={(e) => setEdit({ ...edit, assigned_to: e.target.value })}
              >
                {employees
                  .filter((e) => e.is_active && e.role === 'employee')
                  .map((emp) => (
                    <option key={emp.id} value={emp.id}>
                      {emp.name} — {emp.designation}
                    </option>
                  ))}
              </select>
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setEditing(false)}
                className="btn-outline"
              >
                {t('common.cancel')}
              </button>
              <button disabled={busy} className="btn-primary">
                <Save size={14} />
                {t('task.saveEdits')}
              </button>
            </div>
          </form>
        )}
      </div>

      {/* Letter */}
      {task.formatted_letter && !editing && (
        <details className="card">
          <summary className="cursor-pointer font-medium flex items-center gap-2">
            <FileText size={16} className="text-gov-green-dark" />
            {t('task.letter')}
          </summary>
          <pre className="whitespace-pre-wrap text-sm mt-3 bg-gov-panel p-3 rounded ring-1 ring-gov-border">
            {task.formatted_letter}
          </pre>
        </details>
      )}

      {/* Status update */}
      {(isAssignee || isDfo) && allowedTransitions.length > 0 && (
        <div className="card space-y-3">
          <h2 className="font-medium">Status update</h2>
          <textarea
            className="input"
            rows={3}
            value={updateMsg}
            onChange={(e) => setUpdateMsg(e.target.value)}
            placeholder={t('task.addNote')}
          />
          <div className="flex flex-wrap gap-2 items-center">
            <VoiceRecorder
              label={voiceNote ? '✓ Voice note attached' : t('task.voiceNote')}
              onAudio={(blob) => setVoiceNote(blob)}
            />
            {voiceNote && (
              <button
                onClick={() => setVoiceNote(null)}
                className="btn-ghost text-xs"
                type="button"
              >
                <X size={12} /> remove
              </button>
            )}
          </div>
          <div className="flex flex-wrap gap-2 pt-1">
            {allowedTransitions.map((target) => (
              <button
                key={target}
                disabled={busy}
                onClick={() => handleStatus(target)}
                className="btn-outline text-sm"
              >
                → {t(`task.statusLabels.${target}`)}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Proof upload */}
      {isAssignee && (
        <form onSubmit={handleUploadProof} className="card space-y-3">
          <h2 className="font-medium flex items-center gap-2">
            <Camera size={16} className="text-emerald-700" />
            {t('task.uploadProof')}
          </h2>
          <input
            className="input"
            placeholder="What does this proof show?"
            value={caption}
            onChange={(e) => setCaption(e.target.value)}
            maxLength={500}
          />
          <label className="flex items-center justify-center gap-2 rounded-lg border-2 border-dashed border-gov-border bg-gov-panel py-6 cursor-pointer hover:bg-gov-green-soft/50 transition">
            <Upload size={18} className="text-gov-muted" />
            <span className="text-sm text-gov-muted">
              {file ? file.name : 'Tap to choose photo, video, audio, or PDF'}
            </span>
            <input
              type="file"
              accept="image/*,video/*,audio/*,application/pdf"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="hidden"
            />
          </label>
          <div className="flex justify-end">
            <button
              disabled={busy || !file || !caption.trim()}
              className="btn-primary text-sm"
            >
              {t('common.submit')}
            </button>
          </div>
        </form>
      )}

      {/* Proof gallery */}
      {proofs.length > 0 && (
        <div className="card">
          <h2 className="font-medium mb-3 flex items-center gap-2">
            <ImageIcon size={16} className="text-gov-green-dark" />
            {t('task.proofs')} ({proofs.length})
          </h2>
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-3">
            {proofs.map((p) => (
              <button
                key={p.id}
                type="button"
                onClick={() => setLightbox(p)}
                className="relative aspect-square rounded-lg overflow-hidden ring-1 ring-gov-border bg-gov-panel hover:ring-gov-green-mid"
              >
                {p.file_type === 'image' ? (
                  <img
                    src={p.file_url}
                    alt={p.caption}
                    className="w-full h-full object-cover"
                    loading="lazy"
                  />
                ) : (
                  <div className="w-full h-full grid place-items-center text-gov-muted">
                    <FileTypeBadge type={p.file_type} />
                  </div>
                )}
                <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/60 to-transparent text-white text-[11px] px-2 py-1 line-clamp-1 text-left">
                  {p.caption}
                </div>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Timeline */}
      {timeline.length > 0 && (
        <div className="card">
          <h2 className="font-medium mb-3">{t('task.timeline')}</h2>
          <ol className="relative ml-3 border-l border-gov-border space-y-4">
            {timeline.map((entry, i) => (
              <li key={i} className="pl-5 relative">
                <span
                  className={`timeline-dot ${
                    entry.kind === 'created'
                      ? 'bg-emerald-500'
                      : entry.kind === 'proof'
                      ? 'bg-amber-500'
                      : 'bg-sky-500'
                  }`}
                />
                <div className="flex items-center justify-between flex-wrap gap-2">
                  <div className="text-xs text-gov-muted">
                    {new Date(entry.at).toLocaleString()}
                    {entry.actor ? ` · ${entry.actor}` : ''}
                  </div>
                  {entry.status && <StatusBadge value={entry.status} />}
                </div>
                <div className="text-sm mt-1 whitespace-pre-line">{entry.detail}</div>
                {entry.voice_note_url && (
                  <audio
                    controls
                    src={entry.voice_note_url}
                    className="mt-2 max-w-full"
                  />
                )}
                {entry.file_url && (
                  <a
                    href={entry.file_url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-xs underline text-gov-green-dark"
                  >
                    {t('common.view')} {entry.file_type || 'file'} →
                  </a>
                )}
              </li>
            ))}
          </ol>
        </div>
      )}

      {/* Lightbox */}
      {lightbox && (
        <div
          onClick={() => setLightbox(null)}
          className="fixed inset-0 bg-black/80 z-50 grid place-items-center p-4"
        >
          <div className="max-w-3xl w-full" onClick={(e) => e.stopPropagation()}>
            {lightbox.file_type === 'image' ? (
              <img
                src={lightbox.file_url}
                alt={lightbox.caption}
                className="max-h-[80vh] mx-auto rounded-lg"
              />
            ) : lightbox.file_type === 'video' ? (
              <video controls src={lightbox.file_url} className="w-full rounded-lg" />
            ) : lightbox.file_type === 'audio' ? (
              <audio controls src={lightbox.file_url} className="w-full" />
            ) : (
              <iframe
                src={lightbox.file_url}
                title={lightbox.caption}
                className="w-full h-[70vh] rounded-lg bg-white"
              />
            )}
            <div className="text-center text-sm text-white mt-3">{lightbox.caption}</div>
            <div className="text-center mt-2">
              <button
                onClick={() => setLightbox(null)}
                className="btn-outline text-white border-white"
              >
                <X size={14} />
                {t('common.close')}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function Field({ label, icon: Icon, children }) {
  return (
    <div>
      <dt className="text-gov-muted text-xs flex items-center gap-1">
        {Icon && <Icon size={12} />}
        {label}
      </dt>
      <dd className="mt-0.5">{children}</dd>
    </div>
  );
}

function FileTypeBadge({ type }) {
  return (
    <div className="text-center">
      <div className="font-mono text-xs uppercase">{type}</div>
      <div className="text-[10px]">file</div>
    </div>
  );
}
