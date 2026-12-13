// The next 14 days as a strip, with each open deadline on its day.
export default function Horizon({ today, deadlines }) {
  const start = new Date(`${today}T00:00:00Z`);
  const days = Array.from({ length: 14 }, (_, i) => new Date(start.getTime() + i * 86_400_000));
  const fmt = (d, opts) => d.toLocaleDateString("en-IN", { timeZone: "UTC", ...opts });

  return (
    <ol className="grid grid-cols-7 gap-px overflow-hidden rounded-2xl border border-line bg-line lg:grid-cols-14">
      {days.map((d, i) => {
        const due = deadlines.filter((x) => !x.done && x.due_date === d.toISOString().slice(0, 10));
        return (
          <li key={d.toISOString()} aria-current={i === 0 ? "date" : undefined}
              className={`h-28 min-w-0 p-2 lg:h-56 ${i === 0 ? "bg-violet/20" : "bg-panel"}`}>
            <span className="block text-xs text-mist">{fmt(d, { weekday: "short" })}</span>
            <span className={`font-display text-2xl ${i === 0 ? "text-lilac" : ""}`}>{fmt(d, { day: "numeric" })}</span>
            {(i === 0 || d.getUTCDate() === 1) && <span className="block text-xs text-mist">{fmt(d, { month: "short" })}</span>}
            {due.length > 0 && (
              <a href="#deadlines" className="mt-2 block" aria-label={`${due.length} due: ${due.map((x) => x.title).join("; ")}`}>
                <span className="block rounded bg-violet px-1 text-center text-xs font-semibold text-ink lg:hidden">{due.length}</span>
                {due.slice(0, 3).map((x) => (
                  <span key={x.id} title={x.title} className="mb-1 hidden truncate rounded bg-violet px-1.5 py-0.5 text-xs font-semibold text-ink lg:block">{x.title}</span>
                ))}
                {due.length > 3 && <span className="hidden text-xs text-lilac lg:block">+{due.length - 3} more</span>}
              </a>
            )}
          </li>
        );
      })}
    </ol>
  );
}
