// One fixed vocabulary. The order also matches Python's sorted() on these ASCII names.
const names = ["A", "B", ...Array.from({length:32}, (_,i) => "S" + (i+1))].sort();
const ids = new Map(names.map((name, i) => [name, i]));
const N = names.length, FAN = 8, ROOT = 255;
const FROM_A = 1, FROM_B = 2, ACTIVE = 4;
const graphKeys = ["answers_match", "roots", "links"];
const linkKeys = ["child", "sources"];
const scope = "Second matching check under declared dependencies only. A gap or cycle leaves a trace incomplete. Shared ancestry suffices for overlap. Source authenticity, statistical independence and truth remain unverified.";

export class InputError extends Error {}

function requireInput(ok, reason) {
  if (!ok) throw new InputError(reason);
}

export function exactFields(value, keys) {
  if (value === null || typeof value !== "object" || Array.isArray(value)) return false;
  for (let i = 0; i < keys.length; i++) if (!Object.hasOwn(value, keys[i])) return false;
  for (const key in value) if (Object.hasOwn(value, key) && !keys.includes(key)) return false;
  return true;
}

// A workspace only contains byte-sized numbers. It never holds references to callers.
// Degree is 0 for an unknown source, ROOT for an original, or 1..8 for a link.
function workspace() {
  const bytes = new Uint8Array(N * (2 + FAN));
  return {bytes, degree:bytes.subarray(0,N), flags:bytes.subarray(N,2*N),
          edges:bytes.subarray(2*N)};
}

function readGraph(graph, w) {
  requireInput(exactFields(graph, graphKeys) && typeof graph.answers_match === "boolean",
    "Expected an agreement boolean, roots and links.");
  const {roots, links} = graph;
  requireInput(Array.isArray(roots) && roots.length <= 32, "Expected at most 32 roots.");
  requireInput(Array.isArray(links) && links.length <= N, "Expected at most 34 links.");
  for (let i = 0; i < roots.length; i++) {
    const id = ids.get(roots[i]);
    requireInput(id >= 2, "Original checks must use aliases S1 through S32.");
    requireInput(w.degree[id] === 0, "Duplicate original check.");
    w.degree[id] = ROOT;
  }
  for (let i = 0; i < links.length; i++) {
    const link = links[i];
    requireInput(exactFields(link, linkKeys), "Expected a child alias and its sources.");
    const child = ids.get(link.child), sources = link.sources;
    requireInput(child !== undefined, "Expected a child alias and its sources.");
    requireInput(w.degree[child] === 0, "An alias was defined twice.");
    requireInput(Array.isArray(sources) && sources.length >= 1 && sources.length <= FAN,
      "Provide one to eight distinct source aliases per link.");
    w.degree[child] = sources.length;
    const start = FAN * child;
    for (let j = 0; j < sources.length; j++) {
      const id = ids.get(sources[j]);
      requireInput(id !== undefined, "Expected a source alias.");
      for (let k = 0; k < j; k++)
        requireInput(w.edges[start+k] !== id, "Duplicate source on a link.");
      w.edges[start+j] = id;
    }
  }
}

// At most 34 levels. Rejoining a finished path is fine. A back edge is a cycle.
// Always visit all branches, even after a gap, to preserve evidence of overlap.
function visit(w, node, side) {
  if (w.flags[node] & ACTIVE) return false;
  if (w.flags[node] & side) return true;
  w.flags[node] |= side;
  const count = w.degree[node];
  if (count === ROOT) return true;
  if (count === 0) return false;
  w.flags[node] |= ACTIVE;
  let complete = true;
  const start = node * FAN;
  for (let i = 0; i < count; i++)
    if (!visit(w, w.edges[start+i], side)) complete = false;
  w.flags[node] &= ~ACTIVE;
  return complete;
}

function evaluate(graph, w) {
  readGraph(graph, w);
  const doneA = visit(w, 0, FROM_A), doneB = visit(w, 1, FROM_B);
  const common = [], missing = [], incomplete = [];
  for (let id = 0; id < N; id++) {
    const mask = w.flags[id];
    requireInput(mask || !w.degree[id], "Remove unrelated nodes.");
    if (mask === (FROM_A | FROM_B)) common.push(names[id]);
    if (mask && !w.degree[id]) missing.push(names[id]);
  }
  if (!doneA) incomplete.push("A");
  if (!doneB) incomplete.push("B");
  const overlap = common.length ? "shared" : incomplete.length ? "open" : "distinct";
  const second = !graph.answers_match || overlap === "shared" ? "no" :
    overlap === "distinct" ? "yes" : "open";
  return {match:graph.answers_match ? "yes" : "no", overlap, second,
    common_nodes:common, missing_nodes:missing, incomplete_traces:incomplete, scope};
}

// Take the slot out of circulation while in use. A reentrant caller gets a fresh slot.
// No await, request, response or I/O object may cross this boundary.
let spare = workspace();
export function check(graph) {
  const w = spare ?? workspace();
  spare = null;
  try {
    return evaluate(graph, w);
  } finally {
    w.bytes.fill(0);
    spare = w;
  }
}

const sourceCheck=check;
