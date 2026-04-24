import styles from "../Console.module.css";

export type ConnectionStatus = "checking" | "online" | "offline";

interface HeaderBarProps {
  status: ConnectionStatus;
  message: string;
}

export function HeaderBar({ status, message }: HeaderBarProps) {
  const statusClass =
    status === "online"
      ? styles.statusOnline
      : status === "offline"
        ? styles.statusOffline
        : styles.statusChecking;

  return (
    <header className={styles.header}>
      <div>
        <h1 className={styles.title}>AIGC Workflow Execution Console</h1>
        <p className={styles.subtitle}>
          Lightweight control panel for task routing, orchestration state, steps timeline, and fail-fast behavior.
        </p>
      </div>
      <div className={`${styles.connectionBadge} ${statusClass}`}>
        <span className={styles.connectionDot} />
        <span>{message}</span>
      </div>
    </header>
  );
}

