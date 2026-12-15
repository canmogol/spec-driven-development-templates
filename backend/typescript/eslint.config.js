// ESLint with typescript-eslint's strict, type-aware rules. The portability and architecture rules below keep the app
// free of Node-only APIs (so it runs on Workers and Lambda@Edge too) and keep each side effect in one file.
import js from "@eslint/js";
import tseslint from "typescript-eslint";

const NODE_ENTRY = ["src/node.ts", "src/node-server.ts"];
const NODE_GLOBALS = ["process", "Buffer", "require", "__dirname", "__filename", "global", "setImmediate"].map(
  (name) => ({
    name,
    message: "Node globals only in src/node.ts and src/node-server.ts; read settings through loadConfig(env).",
  }),
);
const NO_FETCH = { name: "fetch", message: "Outbound HTTP goes through one module (src/outbound/); add it there." };

export default tseslint.config(
  { ignores: ["dist/", "coverage/", "reports/", ".stryker-tmp/"] },
  js.configs.recommended,
  ...tseslint.configs.strictTypeChecked,
  ...tseslint.configs.stylisticTypeChecked,
  {
    languageOptions: {
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
    linterOptions: { reportUnusedDisableDirectives: "error" },
  },
  {
    files: ["src/**/*.ts"],
    ignores: NODE_ENTRY,
    rules: {
      "no-restricted-imports": [
        "error",
        {
          patterns: [
            {
              regex: "^node:",
              message: "Node modules only in the Node entry files: the app must run on Workers and Lambda@Edge.",
            },
            { regex: "^@hono/node-server", message: "The Node adapter only in src/node-server.ts." },
          ],
          paths: ["fs", "path", "os", "http", "https", "net", "child_process", "process", "crypto", "buffer"].map(
            (name) => ({
              name,
              message: "Node modules only in the Node entry files: the app must run on other runtimes too.",
            }),
          ),
        },
      ],
      "no-restricted-globals": ["error", ...NODE_GLOBALS, NO_FETCH],
    },
  },
  {
    files: ["src/outbound/**/*.ts"],
    rules: { "no-restricted-globals": ["error", ...NODE_GLOBALS] },
  },
  {
    files: ["*.js", "*.mjs"],
    extends: [tseslint.configs.disableTypeChecked],
  },
);
