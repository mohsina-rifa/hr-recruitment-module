import js from "@eslint/js";
import globals from "globals";

// Run from the repository root (see the lint script), so the browser code in
// app/static/js is inside ESLint's base path. The vendored Alpine build is
// third-party code and is not linted.
export default [
  { ignores: ["web/node_modules/**", "app/static/lib/**"] },
  {
    files: ["app/static/js/**/*.js"],
    ...js.configs.recommended,
    languageOptions: { ecmaVersion: 2024, sourceType: "module", globals: globals.browser },
  },
  {
    files: ["web/**/*.js"],
    ...js.configs.recommended,
    languageOptions: { ecmaVersion: 2024, sourceType: "module", globals: globals.node },
  },
];
