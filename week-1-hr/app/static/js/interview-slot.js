// One booking as the Schedule and Reschedule dialogs edit it: the interviewer and the start
// and end, each entered as a Dhaka date and time. Dhaka is UTC+6 all year (no daylight
// saving), so "+06:00" turns the inputs into an exact instant. The client checks are a
// convenience only; the server decides (BR1.3-BR1.5).
import { fieldMessages } from "./api.js";

export const CHOOSE_INTERVIEWER = "Choose an interviewer.";
export const ENTER_START = "Enter the start date and time.";
export const ENTER_END = "Enter the end date and time.";
export const SAVE_ERROR = "The interview could not be saved. Please try again.";
export const INTERVIEWERS_ERROR = "The interviewers could not be loaded. Close this and try again.";

const DHAKA = "Asia/Dhaka";
const DHAKA_PARTS = new Intl.DateTimeFormat("en-CA", {
  timeZone: DHAKA,
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23",
});
const DHAKA_DAY_TIME = new Intl.DateTimeFormat("en-GB", {
  timeZone: DHAKA,
  day: "numeric",
  month: "short",
  year: "numeric",
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23",
});

// "15 Jun 2026, 10:00": the one Dhaka date-and-time format of the staff screens.
export function dhakaDayTime(instant) {
  return DHAKA_DAY_TIME.format(new Date(instant));
}

// An instant as the date and time inputs show it in Dhaka: { date: "2026-06-15", time: "10:00" }.
export function dhakaParts(instant) {
  const parts = Object.fromEntries(
    DHAKA_PARTS.formatToParts(new Date(instant)).map((part) => [part.type, part.value]),
  );
  return { date: `${parts.year}-${parts.month}-${parts.day}`, time: `${parts.hour}:${parts.minute}` };
}

export function dhakaInstant(date, time) {
  return date && time ? `${date}T${time}:00+06:00` : "";
}

// "15 Jun 2026, 10:00 to 11:00 (Dhaka time)"; the end's day is named when it differs.
export function slotText(startsAt, endsAt) {
  const sameDay = dhakaParts(startsAt).date === dhakaParts(endsAt).date;
  const end = sameDay ? dhakaParts(endsAt).time : dhakaDayTime(endsAt);
  return `${dhakaDayTime(startsAt)} to ${end} (Dhaka time)`;
}

export function emptySlot() {
  return {
    interviewers: [],
    interviewer: "",
    startDate: "",
    startTime: "",
    endDate: "",
    endTime: "",
    sending: false,
    message: "",
    fieldErrors: {},
  };
}

export function slotFromInterview(interview) {
  const start = dhakaParts(interview.starts_at);
  const end = dhakaParts(interview.ends_at);
  return {
    ...emptySlot(),
    interviewer: String(interview.interviewer.id),
    startDate: start.date,
    startTime: start.time,
    endDate: end.date,
    endTime: end.time,
  };
}

export function slotBody(slot) {
  return {
    interviewer: Number(slot.interviewer),
    starts_at: dhakaInstant(slot.startDate, slot.startTime),
    ends_at: dhakaInstant(slot.endDate, slot.endTime),
  };
}

export function slotProblem(slot) {
  const fields = {};
  if (!slot.interviewer) {
    fields.interviewer = CHOOSE_INTERVIEWER;
  }
  if (!slot.startDate || !slot.startTime) {
    fields.starts_at = ENTER_START;
  }
  if (!slot.endDate || !slot.endTime) {
    fields.ends_at = ENTER_END;
  }
  return Object.keys(fields).length ? { message: "", fieldErrors: fields } : null;
}

// A field message goes beside its field; a clash or a wrong step goes above the form.
export function slotMessages(result) {
  if (result.status === 409 || result.status === 422) {
    const fields = fieldMessages(result.fields);
    const general = fields.non_field_errors ?? (Object.keys(fields).length ? "" : result.message);
    return { message: general, fieldErrors: fields };
  }
  return { message: SAVE_ERROR, fieldErrors: {} };
}

// Checks the slot, sends it with `send(body)` and answers the saved interview, or null with
// the messages shown in the dialog, which stays open. A second press while sending does nothing.
export async function submitSlot(slot, send) {
  if (slot.sending) {
    return null;
  }
  const problem = slotProblem(slot);
  if (problem) {
    Object.assign(slot, problem);
    return null;
  }
  Object.assign(slot, { sending: true, message: "", fieldErrors: {} });
  const result = await send(slotBody(slot));
  slot.sending = false;
  if (result.ok) {
    return result.data;
  }
  Object.assign(slot, slotMessages(result));
  return null;
}

// The interviewers to choose from, fetched each time a dialog opens (BR1.6).
export async function loadInterviewers(api, slot) {
  const result = await api.get("/api/v1/users?role=interviewer");
  if (!result.ok) {
    slot.message = INTERVIEWERS_ERROR;
    return;
  }
  slot.interviewers = result.data.results.map((person) => ({ ...person, value: String(person.id) }));
}
