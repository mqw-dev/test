import styles from "../Console.module.css";
import type { TaskStatusResponse } from "../lib/types";

interface TaskSummaryCardProps {
  task: TaskStatusResponse | null;
  isPolling: boolean;
}

function statusClass(status: string): string {
  const normalized = status.toLowerCase();
  if (normalized === "completed") {
    return styles.badgeSuccess;
  }
  if (normalized === "failed") {
    return styles.badgeFailed;
  }
  if (normalized === "running") {
    return styles.badgeRunning;
  }
  return styles.badgePending;
}

export function TaskSummaryCard({ task, isPolling }: TaskSummaryCardProps) {
  return (
    <section className={styles.panel}>
      <div className={styles.summaryHeader}>
        <h2 className={styles.panelTitle}>Task Summary</h2>
        {isPolling ? <span className={styles.pollingLabel}>Polling...</span> : null}
      </div>
      {!task ? (
        <p className={styles.emptyState}>Submit a task to view task_id, mode, status, counters, and timeline.</p>
      ) : (
        <div className={styles.summaryGrid}>
          <div className={styles.summaryItem}>
            <span className={styles.summaryKey}>task_id</span>
            <span className={styles.summaryValueMono}>{task.task_id}</span>
          </div>
          <div className={styles.summaryItem}>
            <span className={styles.summaryKey}>trace_id</span>
            <span className={styles.summaryValueMono}>{task.trace_id}</span>
          </div>
          <div className={styles.summaryItem}>
            <span className={styles.summaryKey}>mode</span>
            <span className={styles.summaryValue}>{task.mode}</span>
          </div>
          <div className={styles.summaryItem}>
            <span className={styles.summaryKey}>provider_requested</span>
            <span className={styles.summaryValue}>{task.provider_requested}</span>
          </div>
          <div className={styles.summaryItem}>
            <span className={styles.summaryKey}>provider_used</span>
            <span className={styles.summaryValue}>{task.provider_used}</span>
          </div>
          <div className={styles.summaryItem}>
            <span className={styles.summaryKey}>fallback_used</span>
            <span className={styles.summaryValue}>{task.fallback_used ? "true" : "false"}</span>
            {task.fallback_used ? (
              <span className={`${styles.statusBadge} ${styles.badgeFallback}`}>fallback active</span>
            ) : null}
          </div>
          <div className={styles.summaryItem}>
            <span className={styles.summaryKey}>status</span>
            <span className={`${styles.statusBadge} ${statusClass(task.status)}`}>{task.status}</span>
          </div>
          <div className={styles.counterRow}>
            <div className={styles.counterCard}>
              <span className={styles.counterLabel}>expected</span>
              <span className={styles.counterValue}>{task.expected_count}</span>
            </div>
            <div className={styles.counterCard}>
              <span className={styles.counterLabel}>success</span>
              <span className={styles.counterValue}>{task.success_count}</span>
            </div>
            <div className={styles.counterCard}>
              <span className={styles.counterLabel}>failed</span>
              <span className={styles.counterValue}>{task.failed_count}</span>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
