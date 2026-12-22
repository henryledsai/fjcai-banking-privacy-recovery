"use client";
import { ErrorState } from "@/components/research";
export default function ErrorPage({ reset }: { reset: () => void }) {
  return <ErrorState reset={reset} />;
}
