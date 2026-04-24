import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import styles from "./Console.module.css";
import { ErrorsPanel } from "./components/ErrorsPanel";
import { HeaderBar, type ConnectionStatus } from "./components/HeaderBar";
import { JsonEditorPanel } from "./components/JsonEditorPanel";
import { RawResponsePanel } from "./components/RawResponsePanel";
import { StepsTimeline } from "./components/StepsTimeline";
import { TaskSummaryCard } from "./components/TaskSummaryCard";
import { TemplatePanel } from "./components/TemplatePanel";
import { checkBackend, createTask, getTaskStatus, toErrorMessage } from "./lib/api";
import { cloneTemplate, stringifyTemplate, type TemplateKey } from "./lib/templates";
import type { TaskCreateRequest, TaskStatusResponse } from "./lib/types";

const POLL_INTERVAL_MS = 1200;
const POLL_TIMEOUT_MS = 45_000;
const CONNECTION_CHECK_INTERVAL_MS = 10_000;

function isTerminalStatus(status: string): boolean {
  const normalized = status.toLowerCase();
  return normalized === "completed" || normalized === "failed" || normalized === "terminal";
}

function initialEditorValue() {
  return stringifyTemplate("normal");
}

function App() {
  const [selectedTemplate, setSelectedTemplate] = useState<TemplateKey>("normal");
  const [editorValue, setEditorValue] = useState<string>(initialEditorValue);
  const [taskResponse, setTaskResponse] = useState<TaskStatusResponse | null>(null);
  const [requestError, setRequestError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [isPolling, setIsPolling] = useState<boolean>(false);
  const [copyState, setCopyState] = useState<"idle" | "copied" | "failed">("idle");

  const [connectionStatus, setConnectionStatus] = useState<ConnectionStatus>("checking");
  const [connectionMessage, setConnectionMessage] = useState<string>("Checking backend...");

  const pollTimerRef = useRef<number | null>(null);
  const pollAbortRef = useRef<AbortController | null>(null);
  const pollInFlightRef = useRef<boolean>(false);
  const pollStartedAtRef = useRef<number>(0);

  const clearPolling = useCallback(() => {
    if (pollTimerRef.current !== null) {
      window.clearInterval(pollTimerRef.current);
      pollTimerRef.current = null;
    }
    if (pollAbortRef.current) {
      pollAbortRef.current.abort();
      pollAbortRef.current = null;
    }
    pollInFlightRef.current = false;
    setIsPolling(false);
  }, []);

  const setTemplate = useCallback((template: TemplateKey) => {
    setSelectedTemplate(template);
    setEditorValue(stringifyTemplate(template));
    setRequestError(null);
  }, []);

  const handleFormat = useCallback(() => {
    try {
      const parsed = JSON.parse(editorValue) as TaskCreateRequest;
      setEditorValue(JSON.stringify(parsed, null, 2));
      setRequestError(null);
    } catch {
      setRequestError("JSON format error: please fix syntax before formatting.");
    }
  }, [editorValue]);

  const startPolling = useCallback(
    (taskId: string) => {
      clearPolling();
      setIsPolling(true);
      pollStartedAtRef.current = Date.now();

      const tick = async () => {
        if (pollInFlightRef.current) {
          return;
        }
        if (Date.now() - pollStartedAtRef.current > POLL_TIMEOUT_MS) {
          setRequestError("Polling timeout: task status did not reach terminal state within 45 seconds.");
          clearPolling();
          return;
        }

        pollInFlightRef.current = true;
        pollAbortRef.current?.abort();
        const controller = new AbortController();
        pollAbortRef.current = controller;

        try {
          const latest = await getTaskStatus(taskId, controller.signal);
          setTaskResponse(latest);
          if (isTerminalStatus(latest.status)) {
            clearPolling();
          }
        } catch (error: unknown) {
          if (error instanceof Error && error.name === "AbortError") {
            return;
          }
          setRequestError(`Polling failed: ${toErrorMessage(error)}`);
          clearPolling();
        } finally {
          pollInFlightRef.current = false;
        }
      };

      void tick();
      pollTimerRef.current = window.setInterval(() => {
        void tick();
      }, POLL_INTERVAL_MS);
    },
    [clearPolling],
  );

  const handleSubmit = useCallback(async () => {
    setRequestError(null);
    setCopyState("idle");

    let payload: TaskCreateRequest;
    try {
      payload = JSON.parse(editorValue) as TaskCreateRequest;
    } catch {
      setRequestError("Invalid JSON: request payload cannot be parsed.");
      return;
    }

    clearPolling();
    setIsSubmitting(true);
    try {
      const created = await createTask(payload);
      setTaskResponse(created);

      if (!isTerminalStatus(created.status)) {
        startPolling(created.task_id);
      }
    } catch (error: unknown) {
      setRequestError(`Submit failed: ${toErrorMessage(error)}`);
    } finally {
      setIsSubmitting(false);
    }
  }, [editorValue, clearPolling, startPolling]);

  const checkConnection = useCallback(async () => {
    try {
      await checkBackend();
      setConnectionStatus("online");
      setConnectionMessage("Backend connected");
    } catch (error) {
      setConnectionStatus("offline");
      setConnectionMessage(`Backend unavailable: ${toErrorMessage(error)}`);
    }
  }, []);

  const handleCopy = useCallback(async () => {
    if (!taskResponse) {
      return;
    }
    try {
      await navigator.clipboard.writeText(JSON.stringify(taskResponse, null, 2));
      setCopyState("copied");
    } catch {
      setCopyState("failed");
    }
  }, [taskResponse]);

  useEffect(() => {
    void checkConnection();
    const timer = window.setInterval(() => {
      void checkConnection();
    }, CONNECTION_CHECK_INTERVAL_MS);
    return () => {
      window.clearInterval(timer);
    };
  }, [checkConnection]);

  useEffect(() => {
    return () => {
      clearPolling();
    };
  }, [clearPolling]);

  const stepList = useMemo(() => taskResponse?.steps ?? [], [taskResponse]);
  const errorList = useMemo(() => taskResponse?.errors ?? [], [taskResponse]);

  const resetToTemplateDefaults = useCallback(() => {
    const payload = cloneTemplate(selectedTemplate);
    setEditorValue(JSON.stringify(payload, null, 2));
    setRequestError(null);
  }, [selectedTemplate]);

  return (
    <div className={styles.page}>
      <HeaderBar status={connectionStatus} message={connectionMessage} />

      <section className={styles.topGrid}>
        <TemplatePanel selectedTemplate={selectedTemplate} onSelect={setTemplate} />
        <JsonEditorPanel
          editorValue={editorValue}
          isSubmitting={isSubmitting}
          onEditorChange={setEditorValue}
          onFormat={handleFormat}
          onReset={resetToTemplateDefaults}
          onSubmit={handleSubmit}
        />
        <TaskSummaryCard task={taskResponse} isPolling={isPolling} />
      </section>

      <section className={styles.bottomGrid}>
        <StepsTimeline steps={stepList} />
        <ErrorsPanel errors={errorList} requestError={requestError} />
        <RawResponsePanel task={taskResponse} copyState={copyState} onCopy={handleCopy} />
      </section>
    </div>
  );
}

export default App;
