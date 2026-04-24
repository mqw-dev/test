import type { TaskCreateRequest, TaskStatusResponse } from "./types";

const JSON_HEADERS = {
  "Content-Type": "application/json",
};

interface ParsedApiError {
  detail: string;
  failureTag?: string;
  code?: string;
}

export class ApiRequestError extends Error {
  status: number;
  detail?: string;
  failureTag?: string;
  code?: string;

  constructor(status: number, detail?: string, failureTag?: string, code?: string) {
    super(detail ?? `Request failed with status ${status}`);
    this.name = "ApiRequestError";
    this.status = status;
    this.detail = detail;
    this.failureTag = failureTag;
    this.code = code;
  }
}

function isAbortError(error: unknown): boolean {
  return error instanceof Error && error.name === "AbortError";
}

function asReadableDetail(value: unknown): string | undefined {
  if (typeof value === "string" && value.trim().length > 0) {
    return value;
  }
  if (value && typeof value === "object") {
    const map = value as Record<string, unknown>;
    if (typeof map.message === "string" && map.message.trim().length > 0) {
      return map.message;
    }
    if (typeof map.detail === "string" && map.detail.trim().length > 0) {
      return map.detail;
    }
  }
  return undefined;
}

async function parseApiError(response: Response): Promise<ParsedApiError> {
  const fallback = response.statusText || "Unknown API error";
  let detail = fallback;
  let failureTag: string | undefined;
  let code: string | undefined;

  try {
    const body = (await response.json()) as Record<string, unknown>;
    const bodyDetail = asReadableDetail(body.detail);
    if (bodyDetail) {
      detail = bodyDetail;
    } else {
      const directMessage = asReadableDetail(body);
      if (directMessage) {
        detail = directMessage;
      }
    }

    if (typeof body.failure_tag === "string" && body.failure_tag.trim().length > 0) {
      failureTag = body.failure_tag;
    }
    if (typeof body.code === "string" && body.code.trim().length > 0) {
      code = body.code;
    }

    if (body.detail && typeof body.detail === "object") {
      const nested = body.detail as Record<string, unknown>;
      if (!failureTag && typeof nested.failure_tag === "string" && nested.failure_tag.trim().length > 0) {
        failureTag = nested.failure_tag;
      }
      if (!code && typeof nested.code === "string" && nested.code.trim().length > 0) {
        code = nested.code;
      }
    }
  } catch {
    // no-op: fallback to status text
  }
  return { detail, failureTag, code };
}

async function requestJson<T>(url: string, init: RequestInit): Promise<T> {
  const response = await fetch(url, init);
  if (!response.ok) {
    const parsed = await parseApiError(response);
    throw new ApiRequestError(response.status, parsed.detail, parsed.failureTag, parsed.code);
  }
  return (await response.json()) as T;
}

export async function checkBackend(signal?: AbortSignal): Promise<void> {
  const response = await fetch("/openapi.json", { method: "GET", signal });
  if (!response.ok) {
    const parsed = await parseApiError(response);
    throw new ApiRequestError(response.status, parsed.detail, parsed.failureTag, parsed.code);
  }
}

export async function createTask(
  payload: TaskCreateRequest,
  signal?: AbortSignal,
): Promise<TaskStatusResponse> {
  return requestJson<TaskStatusResponse>("/tasks", {
    method: "POST",
    headers: JSON_HEADERS,
    body: JSON.stringify(payload),
    signal,
  });
}

export async function getTaskStatus(
  taskId: string,
  signal?: AbortSignal,
): Promise<TaskStatusResponse> {
  return requestJson<TaskStatusResponse>(`/tasks/${encodeURIComponent(taskId)}`, {
    method: "GET",
    signal,
  });
}

export function toErrorMessage(error: unknown): string {
  if (isAbortError(error)) {
    return "Request cancelled";
  }
  if (error instanceof ApiRequestError) {
    const extra: string[] = [];
    if (error.failureTag) {
      extra.push(`tag: ${error.failureTag}`);
    }
    if (error.code) {
      extra.push(`code: ${error.code}`);
    }
    const suffix = extra.length ? ` (${extra.join(", ")})` : "";
    return `[${error.status}] ${error.detail ?? error.message}${suffix}`;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "Unexpected error";
}
