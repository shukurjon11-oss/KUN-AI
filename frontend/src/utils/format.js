const MONTHS = [
  "yanvar",
  "fevral",
  "mart",
  "aprel",
  "may",
  "iyun",
  "iyul",
  "avgust",
  "sentabr",
  "oktabr",
  "noyabr",
  "dekabr",
];

const WEEKDAYS = ["Yakshanba", "Dushanba", "Seshanba", "Chorshanba", "Payshanba", "Juma", "Shanba"];

export function formatNumber(value) {
  const number = Number(value || 0);
  return number.toLocaleString("ru-RU").replace(/,/g, " ");
}

export function formatDecimal(value, digits = 1) {
  const number = Number(value || 0);
  if (Number.isInteger(number)) return String(number);
  return number.toFixed(digits).replace(".", ",");
}

export function todayISO() {
  const now = new Date();
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 10);
}

export function formatDate(value, { withWeekday = false } = {}) {
  if (!value) return "";
  const date = new Date(`${value}T00:00:00`);
  if (Number.isNaN(date.getTime())) return String(value);
  const base = `${date.getDate()} ${MONTHS[date.getMonth()]}`;
  return withWeekday ? `${base}, ${WEEKDAYS[date.getDay()]}` : base;
}

export function formatTime(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleTimeString("uz-UZ", { hour: "2-digit", minute: "2-digit" });
}

export function greetingForHour(hour = new Date().getHours()) {
  if (hour < 12) return "Xayrli tong";
  if (hour < 18) return "Xayrli kun";
  return "Xayrli kech";
}

export function mealTypeLabel(type) {
  return (
    {
      breakfast: "Nonushta",
      lunch: "Tushlik",
      dinner: "Kechki ovqat",
      snack: "Gazak",
    }[type] || "Ovqat"
  );
}

export function toDateTimeLocal(date) {
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 16);
}

export function minutesBetween(startedAt) {
  if (!startedAt) return 0;
  return Math.max(0, Math.floor((Date.now() - new Date(startedAt).getTime()) / 60000));
}
