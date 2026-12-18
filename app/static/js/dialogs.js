// Opening and closing the native <dialog> elements of the staff panels, with the focus
// handling of U4: focus moves to the field marked data-autofocus, and back to the button
// that opened the dialog when it closes. Part of a panel's Alpine data, which keeps
// `opener` and its `$refs`.
import { fieldMessages } from "./api.js";

export const dialogControls = {
  showDialog(ref) {
    this.$nextTick?.(() => {
      const element = this.$refs?.[ref];
      element?.showModal();
      element?.querySelector("[data-autofocus]")?.focus();
    });
  },

  closeDialog(ref, closed) {
    const element = this.$refs?.[ref];
    if (element?.open) {
      // Its close event runs `closed`, as Escape does.
      element.close();
    } else {
      closed.call(this);
    }
  },

  restoreFocus() {
    this.opener?.focus?.();
  },
};

// Sends a dialog with one text field (the cancel reason, the completion note) and answers
// the saved record, or null with the messages shown in the dialog, which stays open.
// `check(text)` is the client's own check ("" when fine); a second press while sending
// does nothing. A field message goes beside the field; a 409 goes above the form; anything
// else gets `failure`.
export async function submitField(form, field, { check, send, failure }) {
  if (form.sending) {
    return null;
  }
  const problem = check(form[field]);
  if (problem) {
    form.fieldErrors = { [field]: problem };
    return null;
  }
  Object.assign(form, { sending: true, message: "", fieldErrors: {} });
  const result = await send({ [field]: form[field] });
  form.sending = false;
  if (result.ok) {
    return result.data;
  }
  const fields = fieldMessages(result.fields);
  const known = result.status === 409 || result.status === 422;
  form.fieldErrors = fields;
  form.message = known ? (fields[field] ? "" : result.message) : failure;
  return null;
}
