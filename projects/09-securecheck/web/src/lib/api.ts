export const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Health = {
  status: string;
  service: string;
  version: string;
  environment: string;
  mock_mode: boolean;
  acceptable_use: string;
  time: string;
};

export type VerificationMethod = "dns_txt" | "http_file";
export type TargetState = "pending" | "verified" | "failed";

export type Challenge = {
  method: VerificationMethod;
  record_name: string | null;
  record_type: string | null;
  record_value: string | null;
  file_url: string | null;
  file_content: string | null;
  instructions: string;
};

export type Target = {
  id: string;
  domain: string;
  method: VerificationMethod;
  state: TargetState;
  token: string;
  created_at: string;
  updated_at: string;
  verified_at: string | null;
  last_checked_at: string | null;
  verification_attempts: number;
  verification_error: string | null;
  challenge: Challenge;
  scan_blocked: boolean;
};

export type VerificationResult = {
  target: Target;
  verified: boolean;
  message: string;
};

export type Scan = {
  id: string;
  target_id: string;
  status: string;
  score: number | null;
  grade: string | null;
  risk_band: string | null;
  started_at: string;
  finished_at: string | null;
  error: string | null;
};

export type Check = {
  id: string;
  scan_id: string;
  category: string;
  name: string;
  status: string;
  summary: string;
  detail: string;
  created_at: string;
};

export type Finding = {
  id: string;
  scan_id: string;
  check_id: string | null;
  title: string;
  severity: string;
  category: string;
  evidence: string;
  remediation: string;
  created_at: string;
  explanation: string | null;
};

export type RemediationStep = {
  priority: number;
  title: string;
  severity: string;
  category: string;
  remediation: string;
};

export type ScanDetail = Scan & {
  domain: string;
  checks: Check[];
  findings: Finding[];
  remediation_plan: RemediationStep[];
};

export type ScanHistoryEntry = {
  id: string;
  status: string;
  score: number | null;
  grade: string | null;
  risk_band: string | null;
  started_at: string;
  finished_at: string | null;
  previous_scan_id: string | null;
  new_findings_count: number;
  resolved_findings_count: number;
  score_change: number | null;
};

export type ScanDiff = {
  scan_id: string;
  previous_scan_id: string | null;
  current_score: number | null;
  previous_score: number | null;
  score_change: number | null;
  new_findings: Finding[];
  resolved_findings: Finding[];
  persisting_count: number;
};

export type DependencyFinding = {
  package: string;
  ecosystem: string;
  installed_version: string;
  declared: string;
  advisory_id: string;
  severity: string;
  title: string;
  detail: string;
  fixed_version: string;
  remediation: string;
};

export type DependencyReport = {
  id: string;
  scan_id: string | null;
  filename: string;
  ecosystem: string;
  created_at: string;
  package_count: number;
  skipped: string[];
  findings: DependencyFinding[];
};

async function errorMessage(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: unknown };
    if (typeof body.detail === "string") {
      return body.detail;
    }
    if (Array.isArray(body.detail)) {
      return body.detail
        .map((item) => {
          if (item && typeof item === "object" && "msg" in item) {
            return String((item as { msg: unknown }).msg);
          }
          return String(item);
        })
        .join(" ");
    }
  } catch {
    // The body was not JSON; fall back to the status message below.
  }
  return `The API returned ${response.status}.`;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiUrl}${path}`, {
    cache: "no-store",
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
  });
  if (!response.ok) {
    throw new Error(await errorMessage(response));
  }
  return (await response.json()) as T;
}

export async function getHealth(): Promise<Health> {
  const response = await fetch(`${apiUrl}/health`, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`The API returned ${response.status}.`);
  }
  return (await response.json()) as Health;
}

export async function listTargets(): Promise<Target[]> {
  return request<Target[]>("/targets");
}

export async function createTarget(domain: string, method: VerificationMethod): Promise<Target> {
  return request<Target>("/targets", {
    method: "POST",
    body: JSON.stringify({ domain, method }),
  });
}

export async function verifyTarget(id: string): Promise<VerificationResult> {
  return request<VerificationResult>(`/targets/${id}/verify`, { method: "POST" });
}

export async function createScan(id: string): Promise<ScanDetail> {
  return request<ScanDetail>(`/targets/${id}/scans`, { method: "POST" });
}

export async function getScan(id: string): Promise<ScanDetail> {
  return request<ScanDetail>(`/scans/${id}`);
}

export async function listScanHistory(targetId: string): Promise<ScanHistoryEntry[]> {
  return request<ScanHistoryEntry[]>(`/targets/${targetId}/scans/history`);
}

export async function getScanDiff(scanId: string): Promise<ScanDiff> {
  return request<ScanDiff>(`/scans/${scanId}/diff`);
}

export async function listDependencyReports(): Promise<DependencyReport[]> {
  return request<DependencyReport[]>("/dependencies");
}

export async function scanDependencies(file: File): Promise<DependencyReport> {
  const form = new FormData();
  form.append("file", file);
  const response = await fetch(`${apiUrl}/dependencies/scan`, {
    method: "POST",
    body: form,
    cache: "no-store",
  });
  if (!response.ok) {
    throw new Error(await errorMessage(response));
  }
  return (await response.json()) as DependencyReport;
}
