import { randomBytes, randomInt } from "node:crypto";
import { NextResponse, type NextRequest } from "next/server";
import { getJob } from "@/lib/readiness/jobs";
import type { ReadinessJob, ScanResult } from "@/lib/readiness/types";

/**
 * Two downloads:
 * - default: every field, including site names and addresses. For your own checking only.
 * - ?public=1: names, addresses and error text removed, safe to publish with the report.
 *   Ids are random, and rows are shuffled within each group. The sample can be
 *   re-drawn from the published seed, so an id derived from the site, or a row
 *   order that follows the draw, would let anyone match a row back to a site.
 */
function shuffled<T>(items: T[]): T[] {
  const a = [...items];
  for (let i = a.length - 1; i > 0; i--) {
    const j = randomInt(i + 1);
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

function toPublicRecord(r: ScanResult) {
  const id = randomBytes(6).toString("hex");
  return {
    id,
    stratum: r.stratum,
    state: r.state,
    status: r.status,
    failure_kind: r.failure_kind,
    http_status: r.http_status,
    scanned_on: r.scanned_at.slice(0, 10),
    scanner_version: r.scanner_version,
    axe_version: r.axe_version,
    attempts: r.attempts?.map((a) => ({ outcome: a.outcome, http_status: a.http_status })),
    violations: r.violations,
    incomplete: r.incomplete,
    h1_count: r.h1_count,
    heading_count: r.heading_count,
    heading_skips: r.heading_skips,
    link_count: r.link_count,
    vague_links: r.vague_links,
    has_lang: r.has_lang,
    reading_grade: r.reading_grade,
  };
}

function publicResults(results: ScanResult[]) {
  const byGroup = new Map<string, ScanResult[]>();
  for (const r of results) {
    const list = byGroup.get(r.stratum) ?? [];
    list.push(r);
    byGroup.set(r.stratum, list);
  }
  return [...byGroup.values()].flatMap((group) => shuffled(group).map(toPublicRecord));
}

function publicMeta(job: ReadinessJob) {
  return {
    id: job.id,
    params: {
      perStratum: job.params.perStratum,
      seed: job.params.seed,
      delayMs: job.params.delayMs,
    },
    summary: job.aggregate?.summaryLine,
    note:
      "Site names, addresses and error text are removed. Ids are random and rows are shuffled within each group, so a row cannot be matched to a site. Dates are in UTC.",
  };
}

export async function GET(
  req: NextRequest,
  ctx: { params: Promise<{ id: string }> },
) {
  const { id } = await ctx.params;
  const job = getJob(id);
  if (!job || job.phase !== "done" || !job.results) {
    return NextResponse.json(
      { error: "Results not ready or job not found." },
      { status: 404 },
    );
  }
  const wantsPublic = req.nextUrl.searchParams.get("public") === "1";
  if (wantsPublic) {
    return NextResponse.json(
      {
        meta: publicMeta(job),
        reach: job.aggregate?.reach,
        results: publicResults(job.results),
      },
      {
        headers: {
          "Content-Disposition": `attachment; filename="readiness-results-public-${id}.json"`,
        },
      },
    );
  }
  return NextResponse.json(
    {
      meta: {
        id: job.id,
        params: job.params,
        summary: job.aggregate?.summaryLine,
        warning: "This file contains site names and addresses. Do not publish it.",
      },
      reach: job.aggregate?.reach,
      results: job.results,
    },
    {
      headers: {
        "Content-Disposition": `attachment; filename="readiness-results-${id}.json"`,
      },
    },
  );
}
