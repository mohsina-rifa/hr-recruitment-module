// Sign-in form and sign-out button for staff.
import { fieldMessages } from "./api.js";

export function loginForm(api, navigate) {
  return {
    email: "",
    password: "",
    errors: {},
    message: "",
    sending: false,

    async submit() {
      this.sending = true;
      const result = await api.post("/api/v1/auth/login", {
        email: this.email,
        password: this.password,
      });
      this.sending = false;
      if (result.ok) {
        navigate(result.data.redirect);
        return;
      }
      // The email stays in the form; only the messages change.
      this.errors = fieldMessages(result.fields);
      this.message = result.message;
    },
  };
}

export function signOut(api, navigate) {
  return {
    message: "",
    sending: false,

    async submit() {
      this.sending = true;
      const result = await api.post("/api/v1/auth/logout");
      this.sending = false;
      // 401 means the session had already ended, which is what signing out wants.
      if (result.ok || result.status === 401) {
        navigate("/login");
        return;
      }
      this.message = result.message;
    },
  };
}
