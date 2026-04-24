import styles from "../Console.module.css";
import type { GenerationError } from "../lib/types";

interface ErrorsPanelProps {
  errors: GenerationError[];
  requestError: string | null;
}

export function ErrorsPanel({ errors, requestError }: ErrorsPanelProps) {
  return (
    <section className={styles.panel}>
      <h2 className={styles.panelTitle}>Errors</h2>
      <p className={styles.panelHint}>Request and workflow errors are highlighted here.</p>
      {requestError ? <div className={styles.errorBanner}>{requestError}</div> : null}
      {errors.length === 0 ? (
        <p className={styles.emptyState}>No workflow errors in current result.</p>
      ) : (
        <ul className={styles.errorList}>
          {errors.map((error, index) => (
            <li key={`${error.code}-${index}`} className={styles.errorItem}>
              <div className={styles.errorItemHead}>
                <span className={styles.errorCode}>{error.code}</span>
                <span className={styles.errorStep}>
                  {error.step_name ? `step: ${error.step_name}` : "step: n/a"}
                </span>
              </div>
              {error.failure_tag ? <p className={styles.errorTag}>tag: {error.failure_tag}</p> : null}
              <p className={styles.errorMessage}>{error.message}</p>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
