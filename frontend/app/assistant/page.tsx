"use client";

import { FormEvent, useState } from "react";
import { BookOpen, Loader2, MessageSquareText, Send } from "lucide-react";
import { TopBar } from "@/components/layout/TopBar";
import { Card } from "@/components/ui/Card";
import * as api from "@/lib/api";
import type { AssistantResponse } from "@/lib/types";

export default function AssistantPage() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<AssistantResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault();
    const value = question.trim();
    if (!value || loading) return;
    setLoading(true);
    setError("");
    try {
      setResult(await api.queryAssistant(value));
    } catch (err) {
      setError(err instanceof Error ? err.message : "The assistant could not answer right now.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <TopBar title="Assistant" subtitle="Answers grounded in your commute data and CommuteAI docs" />
      <main className="mx-auto max-w-3xl px-5 py-8 md:px-8">
        <Card className="overflow-hidden">
          <div className="flex items-start gap-3 border-b border-edge pb-5">
            <div className="rounded-xl bg-goDim p-2.5 text-go"><MessageSquareText size={20} /></div>
            <div>
              <h2 className="font-semibold">What would you like to know?</h2>
              <p className="mt-1 text-sm leading-relaxed text-muted">Ask about your usual commute, recent trends, forecasts, or how CommuteAI works.</p>
            </div>
          </div>
          <form onSubmit={submit} className="mt-5 flex flex-col gap-3 sm:flex-row">
            <label htmlFor="assistant-question" className="sr-only">Question</label>
            <input id="assistant-question" value={question} onChange={(event) => setQuestion(event.target.value)} maxLength={1000}
              placeholder="When should I leave for my usual commute?"
              className="min-w-0 flex-1 rounded-xl border border-edge bg-surface2 px-4 py-3 text-sm text-ink placeholder:text-faint" />
            <button type="submit" disabled={!question.trim() || loading}
              className="inline-flex items-center justify-center gap-2 rounded-xl bg-go px-5 py-3 text-sm font-semibold text-bg transition-opacity disabled:cursor-not-allowed disabled:opacity-40">
              {loading ? <Loader2 size={17} className="animate-spin" /> : <Send size={17} />}
              {loading ? "Thinking" : "Ask"}
            </button>
          </form>
          {error && <p role="alert" className="mt-3 text-sm text-danger">{error}</p>}
        </Card>

        {result && <div className="mt-6 space-y-4 fade-in" aria-live="polite">
          <Card>
            <p className="mb-3 text-xs font-semibold uppercase tracking-wider text-go">CommuteAI answer</p>
            <p className="whitespace-pre-wrap text-sm leading-7 text-ink">{result.answer}</p>
          </Card>
          {result.sources.length > 0 && <Card>
            <div className="mb-4 flex items-center gap-2"><BookOpen size={17} className="text-info" /><h3 className="font-semibold">Sources used</h3></div>
            <ol className="space-y-3">
              {result.sources.map((source, index) => <li key={`${source.source}-${index}`} className="rounded-xl border border-edge bg-surface2 p-4">
                <div className="mb-2 flex items-center justify-between gap-3">
                  <span className="text-xs font-semibold text-info">[{index + 1}] {source.source}</span>
                  {source.similarity !== null && <span className="text-[11px] text-faint">{Math.round(source.similarity * 100)}% match</span>}
                </div>
                <p className="line-clamp-3 text-xs leading-5 text-muted">{source.text}</p>
              </li>)}
            </ol>
          </Card>}
        </div>}
      </main>
    </div>
  );
}
