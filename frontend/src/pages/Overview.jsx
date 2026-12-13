import DeadlineRow from "../components/DeadlineRow.jsx";
import Horizon from "../components/Horizon.jsx";

export default function Overview({ data, refresh }) {
  const next = data.deadlines.filter((d) => !d.done && !d.overdue).slice(0, 3);
  const clashes = data.collisions.length;
  return (
    <>
      <h1 className="text-4xl font-semibold tracking-tight md:text-5xl">Your next two weeks</h1>
      <p className="mt-3 mb-8 max-w-xl text-mist">
        {data.deadlines.length === 0
          ? <>Nothing is tracked yet. <a href="#notices" className="text-lilac underline">Upload a notice</a> to fill this in.</>
          : clashes > 0
            ? <a href="#collisions" className="font-semibold text-amber-200 underline">{clashes} deadline collision{clashes > 1 ? "s" : ""} detected</a>
            : "No collisions right now."}
      </p>
      <Horizon today={data.today} deadlines={data.deadlines} />
      {next.length > 0 && (
        <section className="mt-10">
          <h2 className="mb-3 text-xl font-semibold">Do these first</h2>
          <ul className="max-w-3xl space-y-3">{next.map((d) => <DeadlineRow key={d.id} d={d} refresh={refresh} />)}</ul>
        </section>
      )}
    </>
  );
}
