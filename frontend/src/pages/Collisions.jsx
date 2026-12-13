import { TriangleAlert } from "lucide-react";
import DeadlineRow from "../components/DeadlineRow.jsx";
import { day } from "../lib/format.js";

export default function Collisions({ data, refresh }) {
  const byId = Object.fromEntries(data.deadlines.map((d) => [d.id, d]));
  return (
    <>
      <h1 className="text-4xl font-semibold tracking-tight">Collision Radar</h1>
      <p className="mt-3 max-w-xl text-mist">Open deadlines that fall within 48 hours of each other. A deadline with no time counts as 23:59.</p>
      {data.collisions.length === 0 && <p className="mt-6">No collisions among your tracked deadlines.</p>}
      {data.collisions.map((c) => (
        <section key={c.ids.join()} className={`mt-6 max-w-3xl rounded-2xl border p-4 ${c.severity === "high" ? "border-rose-400/60 bg-rose-400/10" : "border-amber-300/50 bg-amber-300/10"}`}>
          <h2 className="flex items-center gap-2 text-xl font-semibold">
            <TriangleAlert size={20} aria-hidden="true" />{c.ids.length} deadlines within 48 hours
          </h2>
          <p className="mb-3 text-sm text-mist">{c.from === c.to ? day(c.from) : `${day(c.from)} to ${day(c.to)}`}. Start with the earliest.</p>
          <ul className="space-y-3">{c.ids.map((id) => <DeadlineRow key={id} d={byId[id]} refresh={refresh} />)}</ul>
        </section>
      ))}
    </>
  );
}
