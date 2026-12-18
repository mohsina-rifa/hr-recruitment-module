// The Offers dialog of the Applicants page: one applicant's offers, and the steps that create a
// Draft, send it with an expiry date (the snapshot warning shown again first), record the
// candidate's response and withdraw it. It is composed into the applicants panel, whose
// `findRow`, `opener` and dialog controls it uses. The server decides every rule; the
// messages it sends are shown beside the field or above the form. Names and reasons reach
// the page through x-text only (NFR5.31).
import { fieldMessages } from "./api.js";

export const OFFER_STATUS_LABELS = Object.freeze({
  draft: "Draft",
  sent: "Sent",
  accepted: "Accepted",
  declined: "Declined",
  expired: "Expired",
  withdrawn: "Withdrawn",
});
export const TYPE_LABELS = Object.freeze({ permanent: "Permanent", contract: "Contract" });
// Steps at which an applicant may have offers to look at; only Offer may get a new one.
export const OFFER_STEPS = Object.freeze(["offer", "hired", "rejected", "withdrawn"]);
export const OPEN_STATUSES = Object.freeze(["draft", "sent", "accepted"]);
export const LOAD_ERROR = "The offers could not be loaded. Please try again.";
export const SAVE_ERROR = "The offer could not be saved. Please try again.";
export const SALARY_REQUIRED = "Enter the salary in BDT.";
export const EXPIRY_REQUIRED = "Choose an expiry date before sending the offer.";
export const RESPONSE_REQUIRED = "Choose accepted or declined.";
export const REASON_REQUIRED = "Enter a reason for withdrawing the offer.";
export const REASON_MAX = 500;
export const REASON_TOO_LONG = `Enter a reason of at most ${REASON_MAX} characters.`;
const PAGE_SIZE = 100;

const EXPIRY_DAY = new Intl.DateTimeFormat("en-GB", {
  timeZone: "UTC",
  day: "numeric",
  month: "short",
  year: "numeric",
});

export function moneyText(amount) {
  return `${Number(amount).toLocaleString("en-US")} BDT`;
}

// A Dhaka calendar date as the API sends it (2026-06-28), shown as "28 Jun 2026".
export function expiryText(expiresOn) {
  if (!expiresOn) {
    return "No expiry date yet";
  }
  return `Accept by the end of ${EXPIRY_DAY.format(new Date(`${expiresOn}T00:00:00Z`))} (Dhaka time)`;
}

// Each difference between the job now and the application's snapshot, in words (BR2.1).
export function warningText(warning) {
  if (warning.field === "salary") {
    return `The job's salary range has changed: the applicant applied under ${warning.applied} BDT; it is now ${warning.now} BDT.`;
  }
  const applied = TYPE_LABELS[warning.applied] ?? warning.applied;
  const now = TYPE_LABELS[warning.now] ?? warning.now;
  return `The job's employment type has changed: the applicant applied for a ${applied} job; it is now ${now}.`;
}

// What the dialog and the Offers page show for one offer, worked out once per answer.
export function toOffer(offer) {
  return {
    ...offer,
    status_label: OFFER_STATUS_LABELS[offer.status],
    salary_text: moneyText(offer.salary),
    type_label: TYPE_LABELS[offer.employment_type],
    summary_text: `${moneyText(offer.salary)}, ${TYPE_LABELS[offer.employment_type]}`,
    expiry_text: expiryText(offer.expires_on),
    warning_texts: (offer.warnings ?? []).map(warningText),
    letter_url: `/offers/${offer.id}/letter`,
    can_send: offer.status === "draft",
    can_respond: offer.status === "sent",
    can_withdraw: OPEN_STATUSES.includes(offer.status),
  };
}

export function canHaveOffers(row) {
  return OFFER_STEPS.includes(row.step);
}

// The client's own check of each step's one field ("" when fine); the server checks again.
export const CHECKS = Object.freeze({
  create: (offers) => (String(offers.salary).trim() === "" ? { salary: SALARY_REQUIRED } : {}),
  send: (offers) => (offers.expiresOn ? {} : { expires_on: EXPIRY_REQUIRED }),
  respond: (offers) => (offers.response ? {} : { response: RESPONSE_REQUIRED }),
  withdraw: (offers) => {
    const reason = offers.reason.trim();
    if (!reason) {
      return { reason: REASON_REQUIRED };
    }
    return reason.length > REASON_MAX ? { reason: REASON_TOO_LONG } : {};
  },
});

// A refusal: field messages beside their fields, anything else above the form.
export function refusal(result) {
  const fields = fieldMessages(result.fields);
  const known = result.status === 409 || result.status === 422;
  const general = Object.keys(fields).length ? "" : result.message;
  return { fields, message: known ? general : SAVE_ERROR };
}

export function emptyOffers() {
  return {
    row: null,
    items: [],
    loading: false,
    error: "",
    notice: "",
    message: "",
    mode: "list",
    target: null,
    salary: "",
    expiresOn: "",
    response: "",
    reason: "",
    sending: false,
    fieldErrors: {},
  };
}

// Send = change the expiry date when it differs (only a Draft's can change), then send.
async function sendSteps(api, target, expiresOn) {
  if (target.expires_on !== expiresOn) {
    const changed = await api.patch(`/api/v1/offers/${target.id}`, { expires_on: expiresOn });
    if (!changed.ok) {
      return changed;
    }
  }
  return api.post(`/api/v1/offers/${target.id}/send`, {});
}

export function offersPanel(api) {
  const requests = {
    create: (offers) =>
      api.post(`/api/v1/applications/${offers.row.id}/offers`, { salary: Number(offers.salary) }),
    send: (offers) => sendSteps(api, offers.target, offers.expiresOn),
    respond: (offers) =>
      api.post(`/api/v1/offers/${offers.target.id}/response`, { response: offers.response }),
    withdraw: (offers) =>
      api.post(`/api/v1/offers/${offers.target.id}/withdraw`, { reason: offers.reason }),
  };
  const notices = {
    create: "The draft offer is saved.",
    send: "The offer is sent.",
    respond: "The response is saved.",
    withdraw: "The offer is withdrawn.",
  };

  return {
    offers: emptyOffers(),

    get offersTitle() {
      return this.offers.row ? `Offers for ${this.offers.row.full_name}` : "Offers";
    },

    get offersEmpty() {
      const offers = this.offers;
      return !offers.loading && offers.error === "" && offers.items.length === 0;
    },

    get canCreateOffer() {
      const offers = this.offers;
      const open = offers.items.some((item) => OPEN_STATUSES.includes(item.status));
      const ready = !offers.loading && offers.error === "" && offers.mode === "list";
      return ready && offers.row?.step === "offer" && !open;
    },

    get offerStep() {
      const mode = this.offers.mode;
      return {
        create: mode === "create",
        send: mode === "send",
        respond: mode === "respond",
        withdraw: mode === "withdraw",
      };
    },

    get sendWarnings() {
      return this.offers.target?.warning_texts ?? [];
    },

    async openOffers(event) {
      const row = this.findRow(event.currentTarget.dataset.id);
      if (!row || !canHaveOffers(row)) {
        return;
      }
      this.opener = event.currentTarget;
      this.offers = { ...emptyOffers(), row };
      this.showDialog("offersDialog");
      await this.loadOffers();
    },

    async loadOffers() {
      const offers = this.offers;
      offers.loading = true;
      offers.error = "";
      const result = await api.get(
        `/api/v1/applications/${offers.row.id}/offers?page_size=${PAGE_SIZE}`,
      );
      offers.loading = false;
      if (!result.ok) {
        offers.items = [];
        offers.error = LOAD_ERROR;
        return;
      }
      offers.items = result.data.results.map(toOffer);
      this.focusOffers();
    },

    // After loading or saving: the next useful button, Create offer or else Close.
    // Alpine's x-show reveals Create offer one animation frame after the change, so the focus
    // waits for that frame; a hidden button cannot take focus.
    focusOffers() {
      this.$nextTick?.(() => {
        globalThis.requestAnimationFrame?.(() => {
          const button = this.canCreateOffer ? "createOfferButton" : "closeOffersButton";
          this.$refs?.[button]?.focus();
        });
      });
    },

    focusStep() {
      this.$nextTick?.(() => this.$refs?.offersDialog?.querySelector("form [data-autofocus]")?.focus());
    },

    startStep(mode, target, values = {}) {
      Object.assign(this.offers, { mode, target, message: "", notice: "", fieldErrors: {}, ...values });
      this.focusStep();
    },

    findOffer(event) {
      return this.offers.items.find((item) => String(item.id) === event.currentTarget.dataset.id);
    },

    startCreate() {
      this.startStep("create", null, { salary: "" });
    },

    startSend(event) {
      const target = this.findOffer(event);
      if (target?.can_send) {
        this.startStep("send", target, { expiresOn: target.expires_on ?? "" });
      }
    },

    startRespond(event) {
      const target = this.findOffer(event);
      if (target?.can_respond) {
        this.startStep("respond", target, { response: "" });
      }
    },

    startWithdraw(event) {
      const target = this.findOffer(event);
      if (target?.can_withdraw) {
        this.startStep("withdraw", target, { reason: "" });
      }
    },

    backToOffers() {
      Object.assign(this.offers, { mode: "list", target: null, message: "", fieldErrors: {} });
      this.focusOffers();
    },

    // One submit for every step: the client check, the request, then the list read again so
    // the dialog shows each offer as the server now has it.
    async submitStep(mode) {
      const offers = this.offers;
      if (offers.sending) {
        return;
      }
      const problems = CHECKS[mode](offers);
      if (Object.keys(problems).length) {
        offers.fieldErrors = problems;
        return;
      }
      Object.assign(offers, { sending: true, message: "", fieldErrors: {} });
      const result = await requests[mode](offers);
      offers.sending = false;
      if (!result.ok) {
        const { fields, message } = refusal(result);
        offers.fieldErrors = fields;
        offers.message = message;
        return;
      }
      Object.assign(offers, { mode: "list", target: null });
      await this.loadOffers();
      offers.notice = notices[mode];
    },

    async sendCreate() {
      await this.submitStep("create");
    },

    async sendOffer() {
      await this.submitStep("send");
    },

    async sendResponse() {
      await this.submitStep("respond");
    },

    async sendWithdraw() {
      await this.submitStep("withdraw");
    },

    // Escape closes the dialog, except while a change is on its way.
    keepOffersWhileSending(event) {
      if (this.offers.sending) {
        event.preventDefault();
      }
    },

    closeOffers() {
      this.closeDialog("offersDialog", this.offersClosed);
    },

    offersClosed() {
      this.offers = emptyOffers();
      this.restoreFocus();
    },
  };
}
