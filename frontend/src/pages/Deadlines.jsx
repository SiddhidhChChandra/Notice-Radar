import DeadlineRow from "../components/DeadlineRow.jsx";

export default function Deadlines({ data, refresh }) {
  const groups = [
    ["Upcoming", data.deadlines.filter((d) => !d.done && !d.overdue)],
    ["Overdue", data.deadlines.filter((d) => d.overdue)],
    ["Done", data.deadlines.filter((d) => d.done)],
  ];
  return (
    <>
      <h1 className="text-4xl font-semibold tracking-tight">My Deadlines</h1>
      {data.deadlines.length === 0 && (
        <p className="mt-6 text-mist">No deadlines yet. <a href="#notices" className="text-lilac underline">Upload a notice</a>.</p>
      )}
      {groups.map(([name, items]) => items.length > 0 && (
        <section key={name} className="mt-8">
          <h2 className="mb-3 text-xl font-semibold">{name}</h2>
          <ul className="max-w-3xl space-y-3">{items.map((d) => <DeadlineRow key={d.id} d={d} refresh={refresh} />)}</ul>
        </section>
      ))}
    </>
  );
}
