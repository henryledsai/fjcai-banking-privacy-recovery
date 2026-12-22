import next from "eslint-config-next/core-web-vitals";
import ts from "eslint-config-next/typescript";
export default [
  ...next,
  ...ts,
  {
    ignores: [
      "out/**",
      ".next/**",
      "output/**",
      "next-env.d.ts",
      "evidence/**",
    ],
  },
];
