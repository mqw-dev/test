import type { TemplateKey } from "../lib/templates";
import { TEMPLATE_KEYS, TEMPLATE_LABELS } from "../lib/templates";
import styles from "../Console.module.css";

interface TemplatePanelProps {
  selectedTemplate: TemplateKey;
  onSelect: (template: TemplateKey) => void;
}

export function TemplatePanel({ selectedTemplate, onSelect }: TemplatePanelProps) {
  return (
    <section className={styles.panel}>
      <h2 className={styles.panelTitle}>Templates</h2>
      <p className={styles.panelHint}>Click a template to auto-fill request JSON.</p>
      <div className={styles.templateList}>
        {TEMPLATE_KEYS.map((key) => {
          const selected = selectedTemplate === key;
          return (
            <button
              key={key}
              type="button"
              className={`${styles.templateButton} ${selected ? styles.templateButtonActive : ""}`}
              onClick={() => onSelect(key)}
            >
              {TEMPLATE_LABELS[key]}
            </button>
          );
        })}
      </div>
    </section>
  );
}

