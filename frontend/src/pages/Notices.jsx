import { useState } from "react";
import { Upload } from "lucide-react";
import { deleteNotice, pdfUrl, uploadNotice } from "../lib/api.js";

const FIELDS = [["eligibility", "Eligibility"], ["required_documents", "Documents"], ["actions", "What to do"]];

export default function Notices({ data, refresh }) {
  const [state, setState] = useState({ busy: false, messages: [] });

  async function upload(fileList) {
    const files = [...fileList];
    const messages = [];
    setState({ busy: true, messages });
    for (const file of files) {
      try {
        const notice = await uploadNotice(file);
        const n = notice.deadlines.length;
        messages.push(`${file.name}: ${n} deadline${n === 1 ? "" : "s"} found.`);
      } catch (e) {
        messages.push(`${file.name}: ${e.message}`);
      }
    }
    await refresh();
    setState({ busy: false, messages });
  }

  async function remove(notice) {
    if (!window.confirm(`Delete “${notice.title}” and its deadlines?`)) return;
    try {
      await deleteNotice(notice.id);
    } catch (e) {
      setState({ busy: false, messages: [e.message] });
    }
    await refresh();
  }

  return (
    <>
      <h1 className="text-4xl font-semibold tracking-tight">Notice Intelligence</h1>
      <label onDragOver={(e) => e.preventDefault()}
             onDrop={(e) => { e.preventDefault(); if (!state.busy) upload(e.dataTransfer.files); }}
             className="mt-6 flex cursor-pointer flex-col items-center rounded-2xl border border-dashed border-violet/60 bg-violet/10 p-8 text-center focus-within:outline-2 focus-within:outline-lilac">
        <Upload className="mb-3 text-lilac" aria-hidden="true" />
        <span className="font-semibold">{state.busy ? "Reading your notice…" : "Upload PDF notices"}</span>
        <span className="mt-1 text-sm text-mist">Choose or drop files. Text PDFs only, up to 4 MB.</span>
        <input type="file" accept="application/pdf,.pdf" multiple disabled={state.busy} className="sr-only"
               onChange={(e) => { upload(e.target.files); e.target.value = ""; }} />
      </label>
      <ul role="status" className="mt-3 text-sm text-lilac">{state.messages.map((m) => <li key={m}>{m}</li>)}</ul>

      <ul className="mt-6 space-y-4">
        {data.notices.map((n) => (
          <li key={n.id} className="rounded-xl border border-line bg-panel p-5">
            <h2 className="text-xl font-semibold break-words">{n.title}</h2>
            <p className="text-sm text-mist capitalize">{n.category}. {n.deadlines.length} deadline(s).</p>
            <p className="text-sm text-lilac">{{ gemini: "Read by Google Gemini", bedrock: "Read by Amazon Bedrock" }[n.extractor] ?? "Read by text rules"}</p>
            {n.warning && <p className="text-sm text-amber-200">{n.warning}</p>}
            {n.department && <p className="text-sm text-mist">{n.department}</p>}
            <p className="mt-3 text-sm break-words">{n.summary}</p>
            {FIELDS.map(([key, label]) => n[key].length > 0 && (
              <div key={key} className="mt-3">
                <h3 className="text-sm font-semibold text-lilac">{label}</h3>
                <ul className="list-disc pl-5 text-sm break-words">{n[key].map((s, i) => <li key={i}>{s}</li>)}</ul>
              </div>
            ))}
            {n.other_dates.length > 0 && (
              <details className="mt-3 text-sm">
                <summary className="cursor-pointer text-amber-200">Dates not tracked as deadlines ({n.other_dates.length})</summary>
                <ul className="mt-1 list-disc pl-5 text-mist">{n.other_dates.map((s, i) => <li key={i}>{s}</li>)}</ul>
              </details>
            )}
            <div className="mt-4 flex gap-4 text-sm">
              <a href={pdfUrl(n.id)} target="_blank" rel="noreferrer" className="text-lilac underline">Open the PDF</a>
              <button onClick={() => remove(n)} className="text-rose-300 underline">Delete</button>
            </div>
          </li>
        ))}
      </ul>
    </>
  );
}
