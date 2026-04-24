import type { TaskCreateRequest } from "./types";

export type TemplateKey = "normal" | "split" | "fail-fast";

const TEMPLATE_MAP: Record<TemplateKey, TaskCreateRequest> = {
  normal: {
    mode: "auto",
    provider: "mock",
    count: 2,
    prompt: "basic generation",
    simulate: {
      failure_rate: 0,
      delay_ms: 150,
      seed: 7,
    },
  },
  split: {
    mode: "auto",
    provider: "mock",
    count: 1,
    front_asset_url: "https://example.com/front.png",
    back_asset_url: "https://example.com/back.png",
    simulate: {
      failure_rate: 0,
      delay_ms: 150,
      seed: 11,
    },
  },
  "fail-fast": {
    mode: "auto",
    provider: "mock",
    count: 1,
    front_asset_url: "https://example.com/front.png",
    back_asset_url: "https://example.com/back.png",
    simulate: {
      fail_steps: ["front"],
      failure_rate: 0,
      delay_ms: 150,
      seed: 13,
    },
  },
};

export const TEMPLATE_LABELS: Record<TemplateKey, string> = {
  normal: "normal",
  split: "split-success",
  "fail-fast": "split-fail-fast",
};

export const TEMPLATE_KEYS: TemplateKey[] = ["normal", "split", "fail-fast"];

export function cloneTemplate(template: TemplateKey): TaskCreateRequest {
  return structuredClone(TEMPLATE_MAP[template]);
}

export function stringifyTemplate(template: TemplateKey): string {
  return JSON.stringify(cloneTemplate(template), null, 2);
}
