import styles from "../Console.module.css";
import type { StepResult } from "../lib/types";

interface StepsTimelineProps {
  steps: StepResult[];
}

function mapDisplayStatus(status: string): { label: string; className: string } {
  const normalized = status.toLowerCase();
  if (normalized === "completed") {
    return { label: "success", className: styles.stepSuccess };
  }
  if (normalized === "failed") {
    return { label: "failed", className: styles.stepFailed };
  }
  if (normalized === "skipped") {
    return { label: "skipped", className: styles.stepSkipped };
  }
  if (normalized === "running") {
    return { label: "running", className: styles.stepRunning };
  }
  return { label: "pending", className: styles.stepPending };
}

export function StepsTimeline({ steps }: StepsTimelineProps) {
  return (
    <section className={styles.panel}>
      <h2 className={styles.panelTitle}>Execution Steps</h2>
      <p className={styles.panelHint}>Rendered from `steps[]` in API response.</p>
      {steps.length === 0 ? (
        <p className={styles.emptyState}>No steps yet.</p>
      ) : (
        <ol className={styles.timelineList}>
          {steps.map((step, index) => {
            const mapped = mapDisplayStatus(step.status);
            return (
              <li key={`${step.step_name}-${index}`} className={styles.timelineItem}>
                <div className={`${styles.timelineDot} ${mapped.className}`}>{index + 1}</div>
                <div className={styles.stepCard}>
                  <div className={styles.stepHeader}>
                    <div className={styles.stepName}>{step.step_name}</div>
                    <span className={`${styles.statusBadge} ${mapped.className}`}>{mapped.label}</span>
                  </div>
                  <div className={styles.stepMeta}>
                    <span>expected: {step.expected_count}</span>
                    <span>success: {step.success_count}</span>
                    <span>failed: {step.failed_count}</span>
                    <span>outputs: {step.outputs.length}</span>
                    <span>duration_ms: {step.duration_ms}</span>
                  </div>
                  {step.error ? (
                    <p className={styles.stepError}>
                      {step.error.code}: {step.error.message}
                    </p>
                  ) : null}
                </div>
              </li>
            );
          })}
        </ol>
      )}
    </section>
  );
}
