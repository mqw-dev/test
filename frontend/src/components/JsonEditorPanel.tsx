import styles from "../Console.module.css";

interface JsonEditorPanelProps {
  editorValue: string;
  isSubmitting: boolean;
  onEditorChange: (value: string) => void;
  onFormat: () => void;
  onReset: () => void;
  onSubmit: () => void;
}

export function JsonEditorPanel({
  editorValue,
  isSubmitting,
  onEditorChange,
  onFormat,
  onReset,
  onSubmit,
}: JsonEditorPanelProps) {
  return (
    <section className={styles.panel}>
      <h2 className={styles.panelTitle}>Request JSON</h2>
      <p className={styles.panelHint}>Edit payload fields (for example `simulate`) before submitting.</p>
      <textarea
        className={styles.jsonEditor}
        spellCheck={false}
        value={editorValue}
        onChange={(event) => onEditorChange(event.target.value)}
      />
      <div className={styles.editorActions}>
        <button type="button" className={styles.secondaryButton} onClick={onFormat}>
          Format JSON
        </button>
        <button type="button" className={styles.secondaryButton} onClick={onReset}>
          Reset Template
        </button>
        <button type="button" className={styles.primaryButton} onClick={onSubmit} disabled={isSubmitting}>
          {isSubmitting ? "Submitting..." : "Submit Task"}
        </button>
      </div>
    </section>
  );
}

