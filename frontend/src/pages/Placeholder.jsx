export default function Placeholder({ section }) {
  const Icon = section.icon;
  return (
    <>
      <h1 className="text-4xl font-semibold tracking-tight">{section.label}</h1>
      <div className="mt-8 max-w-xl rounded-2xl border border-dashed border-line p-8">
        <Icon className="mb-4 text-violet" aria-hidden="true" />
        <p>{section.empty}</p>
        <p className="mt-2 text-sm text-mist">Not built yet. Planned for Phase {section.phase}.</p>
      </div>
    </>
  );
}
