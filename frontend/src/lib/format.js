export const day = (iso) =>
  new Date(`${iso}T00:00:00Z`).toLocaleDateString("en-IN", {
    timeZone: "UTC", weekday: "short", day: "numeric", month: "short", year: "numeric" });

export const clock = (t) => (t ? t.slice(0, 5) : "no time given");

export function countdown(d) {
  if (d.done) return "Done";
  if (d.overdue) return "Overdue";
  if (d.hours_left < 24) return `${Math.max(1, Math.floor(d.hours_left))} h left`;
  return d.days_left === 1 ? "Tomorrow" : `${d.days_left} days left`;
}
