import { describe, expect, it, vi } from "vitest";
import { dialogControls } from "../../app/static/js/dialogs.js";
import {
  CHECKS,
  EXPIRY_REQUIRED,
  LOAD_ERROR,
  REASON_REQUIRED,
  REASON_TOO_LONG,
  RESPONSE_REQUIRED,
  SALARY_REQUIRED,
  SAVE_ERROR,
  canHaveOffers,
  emptyOffers,
  expiryText,
  moneyText,
  offersPanel,
  refusal,
  toOffer,
  warningText,
} from "../../app/static/js/offers-panel.js";
import { compose, listView } from "../../app/static/js/staff-list.js";
import { AT_OFFER, OFFER, clickOn, failed, offerPage, ok } from "./offer-fixtures.js";

// The offers dialog as the applicants panel composes it, with one applicant row at Offer.
function makePanel({ list = ok(offerPage([])), post = ok(OFFER), patch = ok(OFFER), row = AT_OFFER } = {}) {
  const api = {
    get: vi.fn().mockResolvedValue(list),
    post: vi.fn().mockResolvedValue(post),
    patch: vi.fn().mockResolvedValue(patch),
  };
  const panel = compose(listView, dialogControls, offersPanel(api), { rows: [row], opener: null });
  return { panel, api };
}

async function openWith(offers, extra = {}) {
  const made = makePanel({ list: ok(offerPage(offers)), ...extra });
  await made.panel.openOffers(clickOn(AT_OFFER.id));
  return made;
}

describe("offers in words (BR2.1, BR9.5)", () => {
  it("shows the salary in BDT and the expiry date as a Dhaka day", () => {
    expect(moneyText(50000)).toBe("50,000 BDT");
    expect(expiryText("2026-06-28")).toBe("Accept by the end of 28 Jun 2026 (Dhaka time)");
    expect(expiryText(null)).toBe("No expiry date yet");
  });

  it("names a salary and a type difference in words, with both values", () => {
    expect(warningText(OFFER.warnings[0])).toBe(
      "The job's salary range has changed: the applicant applied under 40,000–60,000 BDT; it is now 45,000–65,000 BDT.",
    );
    expect(warningText({ field: "employment_type", applied: "permanent", now: "contract" })).toBe(
      "The job's employment type has changed: the applicant applied for a Permanent job; it is now Contract.",
    );
  });

  it("labels an offer and offers only the actions its status allows", () => {
    const draft = toOffer(OFFER);
    expect([draft.status_label, draft.summary_text, draft.letter_url]).toEqual([
      "Draft",
      "50,000 BDT, Permanent",
      "/offers/11/letter",
    ]);
    expect([draft.can_send, draft.can_respond, draft.can_withdraw]).toEqual([true, false, true]);
    const sent = toOffer({ ...OFFER, status: "sent" });
    expect([sent.can_send, sent.can_respond, sent.can_withdraw]).toEqual([false, true, true]);
    const accepted = toOffer({ ...OFFER, status: "accepted" });
    expect([accepted.can_send, accepted.can_respond, accepted.can_withdraw]).toEqual([false, false, true]);
    for (const status of ["declined", "expired", "withdrawn"]) {
      const final = toOffer({ ...OFFER, status, warnings: undefined });
      expect([final.can_send, final.can_respond, final.can_withdraw]).toEqual([false, false, false]);
      expect(final.warning_texts).toEqual([]);
    }
  });

  it("offers the dialog from Offer on, never before", () => {
    for (const step of ["offer", "hired", "rejected", "withdrawn"]) {
      expect(canHaveOffers({ step })).toBe(true);
    }
    for (const step of ["applied", "screening", "interview"]) {
      expect(canHaveOffers({ step })).toBe(false);
    }
  });
});

describe("the client's own checks and refusals", () => {
  it("asks for each step's one field before sending", () => {
    const offers = { ...emptyOffers(), salary: " ", reason: "  " };
    expect(CHECKS.create(offers)).toEqual({ salary: SALARY_REQUIRED });
    expect(CHECKS.send(offers)).toEqual({ expires_on: EXPIRY_REQUIRED });
    expect(CHECKS.respond(offers)).toEqual({ response: RESPONSE_REQUIRED });
    expect(CHECKS.withdraw(offers)).toEqual({ reason: REASON_REQUIRED });
    expect(CHECKS.withdraw({ reason: "x".repeat(501) })).toEqual({ reason: REASON_TOO_LONG });
    expect(CHECKS.withdraw({ reason: "x".repeat(500) })).toEqual({});
  });

  it("puts a field message beside its field, a 409 above the form and anything else in plain words", () => {
    expect(refusal(failed(422, { salary: ["Enter a salary between 40,000 and 60,000 BDT."] }))).toEqual({
      fields: { salary: "Enter a salary between 40,000 and 60,000 BDT." },
      message: "",
    });
    expect(refusal(failed(409, {}, "No opening left on this job."))).toEqual({
      fields: {},
      message: "No opening left on this job.",
    });
    expect(refusal(failed(500))).toEqual({ fields: {}, message: SAVE_ERROR });
  });
});

describe("loading, empty and error states (AC6.1.7, AC6.1.9, AC6.1.10)", () => {
  it("shows Loading offers while the list is fetched, then the applicant's offers", async () => {
    const { panel, api } = makePanel();
    let finish;
    api.get.mockReturnValue(new Promise((resolve) => (finish = resolve)));

    const opening = panel.openOffers(clickOn(AT_OFFER.id));

    expect(panel.offers.loading).toBe(true);
    expect(panel.offersEmpty).toBe(false);
    expect(panel.offersTitle).toBe("Offers for নুসরাত জাহান");
    finish(ok(offerPage([OFFER])));
    await opening;
    expect(api.get).toHaveBeenCalledWith("/api/v1/applications/7/offers?page_size=100");
    expect(panel.offers.items.map((item) => item.status_label)).toEqual(["Draft"]);
    expect(panel.canCreateOffer).toBe(false);
  });

  it("says no offers yet and offers Create at the Offer step", async () => {
    const { panel } = await openWith([]);

    expect(panel.offersEmpty).toBe(true);
    expect(panel.canCreateOffer).toBe(true);
  });

  it("offers no Create once the applicant has moved on from Offer", async () => {
    const { panel } = await openWith([], { row: { ...AT_OFFER, step: "hired" } });

    expect(panel.canCreateOffer).toBe(false);
  });

  it("shows a plain error, never a blank dialog, when the list cannot be loaded", async () => {
    const { panel } = makePanel({ list: failed(500) });

    await panel.openOffers(clickOn(AT_OFFER.id));

    expect(panel.offers.error).toBe(LOAD_ERROR);
    expect(panel.offersEmpty).toBe(false);
    expect(panel.canCreateOffer).toBe(false);
  });

  it("does not open for an applicant before Offer", async () => {
    const { panel, api } = makePanel({ row: { ...AT_OFFER, step: "interview" } });

    await panel.openOffers(clickOn(AT_OFFER.id));

    expect(api.get).not.toHaveBeenCalled();
    expect(panel.offers.row).toBe(null);
  });
});

describe("creating, sending, responding and withdrawing (US6.1, US6.3, US6.4, US6.10)", () => {
  it("creates a draft with the salary as a number, then reads the list again", async () => {
    const { panel, api } = await openWith([]);
    panel.startCreate();
    expect(panel.offerStep.create).toBe(true);
    panel.offers.salary = "50000";

    await panel.sendCreate();

    expect(api.post).toHaveBeenCalledWith("/api/v1/applications/7/offers", { salary: 50000 });
    expect(api.get).toHaveBeenCalledTimes(2);
    expect(panel.offers.notice).toBe("The draft offer is saved.");
    expect(panel.offers.mode).toBe("list");
  });

  it("keeps the create step open with the salary message on 422", async () => {
    const message = "Enter a salary between 40,000 and 60,000 BDT, the job's current range.";
    const { panel } = await openWith([], { post: failed(422, { salary: [message] }) });
    panel.startCreate();
    panel.offers.salary = "70000";

    await panel.sendCreate();

    expect(panel.offers.fieldErrors.salary).toBe(message);
    expect(panel.offerStep.create).toBe(true);
  });

  it("shows the snapshot warning again before sending (AC6.2.4)", async () => {
    const { panel } = await openWith([OFFER]);

    panel.startSend(clickOn(OFFER.id));

    expect(panel.offerStep.send).toBe(true);
    expect(panel.sendWarnings).toEqual([warningText(OFFER.warnings[0])]);
  });

  it("saves a new expiry date first, then sends", async () => {
    const { panel, api } = await openWith([OFFER]);
    panel.startSend(clickOn(OFFER.id));
    panel.offers.expiresOn = "2026-06-28";

    await panel.sendOffer();

    expect(api.patch).toHaveBeenCalledWith("/api/v1/offers/11", { expires_on: "2026-06-28" });
    expect(api.post).toHaveBeenCalledWith("/api/v1/offers/11/send", {});
    expect(panel.offers.notice).toBe("The offer is sent.");
  });

  it("sends without saving the date again when it is unchanged", async () => {
    const { panel, api } = await openWith([{ ...OFFER, expires_on: "2026-06-28" }]);
    panel.startSend(clickOn(OFFER.id));

    await panel.sendOffer();

    expect(api.patch).not.toHaveBeenCalled();
    expect(api.post).toHaveBeenCalledWith("/api/v1/offers/11/send", {});
  });

  it("does not send when the new date is refused, and shows why beside the date", async () => {
    const message = "The expiry date has passed. Choose today or a later date (Dhaka time).";
    const { panel, api } = await openWith([OFFER], { patch: failed(422, { expires_on: [message] }) });
    panel.startSend(clickOn(OFFER.id));
    panel.offers.expiresOn = "2026-06-01";

    await panel.sendOffer();

    expect(api.post).not.toHaveBeenCalled();
    expect(panel.offers.fieldErrors.expires_on).toBe(message);
  });

  it("asks for a date before sending and shows a 409 above the form", async () => {
    const { panel, api } = await openWith([OFFER], { post: failed(409, {}, "No opening left on this job.") });
    panel.startSend(clickOn(OFFER.id));

    await panel.sendOffer();
    expect(panel.offers.fieldErrors).toEqual({ expires_on: EXPIRY_REQUIRED });
    expect(api.post).not.toHaveBeenCalled();

    panel.offers.expiresOn = "2026-06-28";
    await panel.sendOffer();
    expect(panel.offers.message).toBe("No opening left on this job.");
  });

  it("records the candidate's response on a Sent offer", async () => {
    const { panel, api } = await openWith([{ ...OFFER, status: "sent" }]);
    panel.startRespond(clickOn(OFFER.id));
    panel.offers.response = "accepted";

    await panel.sendResponse();

    expect(api.post).toHaveBeenCalledWith("/api/v1/offers/11/response", { response: "accepted" });
    expect(panel.offers.notice).toBe("The response is saved.");
  });

  it("withdraws with a reason, which it asks for first", async () => {
    const { panel, api } = await openWith([{ ...OFFER, status: "accepted" }]);
    panel.startWithdraw(clickOn(OFFER.id));

    await panel.sendWithdraw();
    expect(panel.offers.fieldErrors).toEqual({ reason: REASON_REQUIRED });

    panel.offers.reason = "The budget was cut.";
    await panel.sendWithdraw();
    expect(api.post).toHaveBeenCalledWith("/api/v1/offers/11/withdraw", { reason: "The budget was cut." });
    expect(panel.offers.notice).toBe("The offer is withdrawn.");
  });

  it("offers no step an offer's status does not allow", async () => {
    const { panel } = await openWith([{ ...OFFER, status: "declined" }]);

    panel.startSend(clickOn(OFFER.id));
    panel.startRespond(clickOn(OFFER.id));
    panel.startWithdraw(clickOn(OFFER.id));

    expect(panel.offers.mode).toBe("list");
  });
});

describe("while sending, and closing (keyboard and focus)", () => {
  it("sends once, and Escape waits while a change is on its way", async () => {
    const { panel, api } = await openWith([]);
    let finish;
    api.post.mockReturnValue(new Promise((resolve) => (finish = resolve)));
    panel.startCreate();
    panel.offers.salary = "50000";

    const sending = panel.sendCreate();
    await panel.sendCreate();

    expect(api.post).toHaveBeenCalledTimes(1);
    const escape = { preventDefault: vi.fn() };
    panel.keepOffersWhileSending(escape);
    expect(escape.preventDefault).toHaveBeenCalled();
    finish(ok(OFFER));
    await sending;
    const later = { preventDefault: vi.fn() };
    panel.keepOffersWhileSending(later);
    expect(later.preventDefault).not.toHaveBeenCalled();
  });

  it("focuses Create offer once x-show has revealed it, else Close", async () => {
    const frames = [];
    vi.stubGlobal("requestAnimationFrame", (callback) => frames.push(callback));
    const { panel } = makePanel();
    const refs = { createOfferButton: { focus: vi.fn() }, closeOffersButton: { focus: vi.fn() } };
    Object.assign(panel, { $nextTick: (callback) => callback(), $refs: refs });

    await panel.openOffers(clickOn(AT_OFFER.id));
    expect(refs.createOfferButton.focus).not.toHaveBeenCalled();
    frames.shift()();
    expect(refs.createOfferButton.focus).toHaveBeenCalledOnce();

    panel.offers.row = { ...AT_OFFER, step: "hired" };
    panel.focusOffers();
    frames.shift()();
    expect(refs.closeOffersButton.focus).toHaveBeenCalledOnce();
    vi.unstubAllGlobals();
  });

  it("goes back to the list from a step, and closing returns focus to the Offers button", async () => {
    const event = clickOn(AT_OFFER.id);
    const { panel } = makePanel({ list: ok(offerPage([OFFER])) });
    await panel.openOffers(event);
    panel.startSend(clickOn(OFFER.id));

    panel.backToOffers();
    expect(panel.offers.mode).toBe("list");
    expect(panel.offers.target).toBe(null);

    panel.closeOffers();
    expect(panel.offers.row).toBe(null);
    expect(event.currentTarget.focus).toHaveBeenCalled();
  });
});
