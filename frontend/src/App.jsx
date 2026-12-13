import { useCallback, useEffect, useState } from "react";
import { SECTIONS } from "./lib/sections.js";
import { getDashboard } from "./lib/api.js";
import Overview from "./pages/Overview.jsx";
import Notices from "./pages/Notices.jsx";
import Deadlines from "./pages/Deadlines.jsx";
import Collisions from "./pages/Collisions.jsx";
import Placeholder from "./pages/Placeholder.jsx";

const PAGES = { overview: Overview, notices: Notices, deadlines: Deadlines, collisions: Collisions };

const fromHash = () => SECTIONS.find((s) => `#${s.id}` === window.location.hash) ?? SECTIONS[0];

export default function App() {
  const [section, setSection] = useState(fromHash);
  const [{ data, error }, setState] = useState({ data: null, error: null });

  useEffect(() => {
    const onHash = () => setSection(fromHash());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  const refresh = useCallback(
    () => getDashboard()
      .then((data) => setState({ data, error: null }))
      .catch((e) => setState((old) => ({ ...old, error: e.message }))),
    [],
  );
  useEffect(() => { refresh(); }, [refresh, section]);

  const status = error ? "Backend unreachable" : data ? "Backend connected" : "Connecting…";
  const Page = PAGES[section.id];

  return (
    <div className="min-h-screen md:flex">
      <aside className="border-line md:sticky md:top-0 md:flex md:h-screen md:w-64 md:flex-col md:border-r">
        <div className="px-5 py-5">
          <p className="font-display text-2xl font-bold">NoticeRadar</p>
          <p className="text-sm text-lilac">Your Campus. Decoded.</p>
        </div>
        <nav aria-label="Main" className="flex gap-1 overflow-x-auto px-3 pb-3 md:flex-col">
          {SECTIONS.filter((s) => !s.phase).map(({ id, label, icon: Icon }) => (
            <a key={id} href={`#${id}`} aria-current={section.id === id ? "page" : undefined}
               className={`flex shrink-0 items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors ${
                 section.id === id ? "bg-violet/20 text-snow" : "text-mist hover:bg-panel hover:text-snow"}`}>
              <Icon size={18} aria-hidden="true" />{label}
            </a>
          ))}
        </nav>
        <p role="status" className="px-5 py-3 text-xs text-mist md:mt-auto md:py-5">
          <span className={`mr-2 inline-block size-2 rounded-full ${error ? "bg-rose-400" : data ? "bg-emerald-400" : "bg-amber-300"}`} />
          {status}
        </p>
      </aside>
      <main className="min-w-0 flex-1 px-5 py-8 md:px-10 md:py-12">
        {error && <p role="alert" className="mb-6 text-rose-300">{error}</p>}
        {!Page ? <Placeholder section={section} />
          : data ? <Page data={data} refresh={refresh} />
          : !error && <p className="text-mist">Loading…</p>}
      </main>
    </div>
  );
}
