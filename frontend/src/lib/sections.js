import { LayoutDashboard, FileText, CalendarClock, Radar, MessageCircle, Megaphone, Bell, UserRound } from "lucide-react";

// `phase` marks what is not built yet, so nothing on screen pretends to work.
export const SECTIONS = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "notices", label: "Notice Intelligence", icon: FileText },
  { id: "deadlines", label: "My Deadlines", icon: CalendarClock },
  { id: "collisions", label: "Collision Radar", icon: Radar },
  { id: "ask", label: "Ask AI", icon: MessageCircle, phase: 4,
    empty: "Ask questions and get answers quoted from your uploaded notices." },
  { id: "pulse", label: "Campus Pulse", icon: Megaphone, phase: 4,
    empty: "Announcements, events and opportunities will be collected here." },
  { id: "notifications", label: "Notifications", icon: Bell, phase: 3,
    empty: "Your reminder history will appear here." },
  { id: "profile", label: "Student Profile", icon: UserRound, phase: 4,
    empty: "Set your branch, year and interests to filter notices." },
];
