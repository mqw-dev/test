import styles from "../Console.module.css";
import type { TaskStatusResponse } from "../lib/types";

interface RawResponsePanelProps {
  task: TaskStatusResponse | null;
  copyState: "idle" | "copied" | "failed";
  onCopy: () => void;
}

export function RawResponsePanel({ task, copyState, onCopy }: RawResponsePanelProps) {
  return (
    <section className={styles.panel}>
      <div className={styles.summaryHeader}>
        <h2 className={styles.panelTitle}>Raw Response</h2>
        <button
          type="button"
          className={styles.secondaryButton}
          onClick={onCopy}
          disabled={!task}
          title="Copy current task JSON"
        >
          {copyState === "copied" ? "Copied" : copyState === "failed" ? "Copy failed" : "Copy JSON"}
        </button>
      </div>
      {!task ? (
        <p className={styles.emptyState}>No response yet.</p>
      ) : (
        <details className={styles.rawDetails}>
          <summary>Expand API response payload</summary>
          <pre className={styles.rawPre}>{JSON.stringify(task, null, 2)}</pre>
        </details>
      )}
    </section>
  );
}

