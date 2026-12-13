import { useState } from "react";
import { Check, ExternalLink, Pencil } from "lucide-react";
import { pdfUrl, updateDeadline } from "../lib/api.js";
import { clock, countdown, day } from "../lib/format.js";

const STATUS = { unverified: "Not checked yet", confirmed: "Confirmed by you", corrected: "Corrected by you" };
const TONE = { high: "text-rose-300", medium: "text-amber-200", low: "text-mist" };
const button = "inline-flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-sm hover:bg-line disabled:opacity-50";
const input = "rounded-lg border border-line bg-ink px-3 py-1.5 text-sm [color-scheme:dark]";

export default function DeadlineRow({ d, refresh }) {
  const [form, setForm] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function save(changes) {
    setBusy(true);
    setError("");
    try {
      await updateDeadline(d, changes);
      setForm(null);
      await refresh();
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <li className={`rounded-xl border border-line bg-panel p-4 ${d.done ? "opacity-60" : ""}`}>
      <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
        <h3 className="min-w-0 font-semibold break-words">{d.title}</h3>
        <span className={`text-sm font-semibold ${d.overdue ? "text-rose-300" : TONE[d.priority]}`}>{countdown(d)}</span>
      </div>
      <p className="mt-1 text-sm text-mist">
        <span className="text-snow">{day(d.due_date)}, {clock(d.due_time)}</span>. {d.priority} priority. {STATUS[d.status]}.
      </p>
      {d.year_inferred && <p className="mt-1 text-sm text-amber-200">The notice gives no year. Check this one.</p>}
      {d.extracted_date && <p className="mt-1 text-sm text-mist">Originally read as {day(d.extracted_date)}.</p>}

      <details className="mt-3">
        <summary className="cursor-pointer text-sm text-lilac">Show the source</summary>
        <blockquote className="mt-2 border-l-2 border-violet pl-3 text-sm break-words">“{d.source_sentence}”</blockquote>
        <p className="mt-2 text-xs text-mist">
          Page {d.page} of “{d.notice_title}”. {d.extractor === "gemini" || d.extractor === "bedrock"
            ? "Suggested by AI; the quote and date were checked against the PDF text."
            : "Found by text rules."} No confidence score.
        </p>
        <a href={pdfUrl(d.notice_id, d.page)} target="_blank" rel="noreferrer"
           className="mt-1 inline-flex items-center gap-1 text-sm text-lilac underline">
          Open the PDF <ExternalLink size={14} aria-hidden="true" />
        </a>
      </details>

      {form ? (
        <form className="mt-3 flex flex-wrap gap-2"
              onSubmit={(e) => { e.preventDefault(); save({ ...form, due_time: form.due_time || null }); }}>
          <input className={`${input} w-full`} aria-label="Title" required maxLength={200} value={form.title}
                 onChange={(e) => setForm({ ...form, title: e.target.value })} />
          <input className={input} aria-label="Date" type="date" required value={form.due_date}
                 onChange={(e) => setForm({ ...form, due_date: e.target.value })} />
          <input className={input} aria-label="Time" type="time" value={form.due_time}
                 onChange={(e) => setForm({ ...form, due_time: e.target.value })} />
          <button className={button} disabled={busy}>Save</button>
          <button type="button" className={button} onClick={() => setForm(null)}>Cancel</button>
        </form>
      ) : (
        <div className="mt-3 flex flex-wrap gap-2">
          {d.status === "unverified" && (
            <button className={button} disabled={busy} onClick={() => save({ confirm: true })}>
              <Check size={14} aria-hidden="true" />Confirm date
            </button>
          )}
          <button className={button} onClick={() =>
            setForm({ title: d.title, due_date: d.due_date, due_time: d.due_time?.slice(0, 5) ?? "" })}>
            <Pencil size={14} aria-hidden="true" />Correct
          </button>
          <button className={button} disabled={busy} onClick={() => save({ done: !d.done })}>
            {d.done ? "Mark not done" : "Mark done"}
          </button>
        </div>
      )}
      {error && <p role="alert" className="mt-2 text-sm text-rose-300">{error}</p>}
    </li>
  );
}
