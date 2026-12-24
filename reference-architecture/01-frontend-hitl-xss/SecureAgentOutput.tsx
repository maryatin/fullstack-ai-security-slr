"use client";

import React, { useState, useMemo } from "react";
import DOMPurify from "isomorphic-dompurify";

interface AgentActionProposal {
  actionId: string;
  toolName: string;
  targetResource: string;
  riskLevel: "LOW" | "HIGH";
  payloadPreview: Record<string, unknown>;
}

interface SecureAgentOutputProps {
  rawMarkdownStream: string;
  pendingAction?: AgentActionProposal | null;
  onApproveAction: (actionId: string) => Promise<void>;
  onRejectAction: (actionId: string) => void;
}

export function SecureAgentOutput({
  rawMarkdownStream,
  pendingAction,
  onApproveAction,
  onRejectAction,
}: SecureAgentOutputProps) {
  const [isExecuting, setIsExecuting] = useState(false);

  // OWASP LLM05 Mitigation: Strip malicious <script>, onerror, and javascript: URIs before rendering
  const sanitizedHtml = useMemo(() => {
    return DOMPurify.sanitize(rawMarkdownStream, {
      ALLOWED_TAGS: ["p", "b", "i", "em", "strong", "code", "pre", "ul", "ol", "li", "br"],
      ALLOWED_ATTR: [],
    });
  }, [rawMarkdownStream]);

  const handleConfirm = async () => {
    if (!pendingAction) return;
    setIsExecuting(true);
    try {
      await onApproveAction(pendingAction.actionId);
    } finally {
      setIsExecuting(false);
    }
  };

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
      <div className="flex items-center justify-between border-b pb-2">
        <span className="text-xs font-semibold uppercase tracking-wider text-emerald-700">
          DOMPurify Sanitized Stream (LLM05 Protected)
        </span>
      </div>

      {/* Safe HTML Rendering */}
      <div
        className="prose prose-sm max-w-none text-slate-800"
        dangerouslySetInnerHTML={{ __html: sanitizedHtml }}
      />

      {/* OWASP LLM06 Mitigation: Human-in-the-Loop Gate for High-Risk Tool Execution */}
      {pendingAction && pendingAction.riskLevel === "HIGH" && (
        <div className="rounded-lg border-l-4 border-amber-500 bg-amber-50 p-4">
          <p className="text-sm font-bold text-amber-900">
            Human-in-the-Loop Approval Required: {pendingAction.toolName}
          </p>
          <p className="mt-1 text-xs text-amber-800">
            Target Resource: <code>{pendingAction.targetResource}</code>
          </p>
          <pre className="mt-2 overflow-x-auto rounded bg-slate-900 p-2 text-xs text-slate-100">
            {JSON.stringify(pendingAction.payloadPreview, null, 2)}
          </pre>
          <div className="mt-3 flex gap-2">
            <button
              onClick={handleConfirm}
              disabled={isExecuting}
              className="rounded-md bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700 disabled:opacity-50"
            >
              {isExecuting ? "Executing..." : "Approve & Execute"}
            </button>
            <button
              onClick={() => onRejectAction(pendingAction.actionId)}
              disabled={isExecuting}
              className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              Reject Action
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
