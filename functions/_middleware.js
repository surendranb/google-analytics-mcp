// One host only + raw edge telemetry (same Analytics Engine schema as free-inference / free-sandboxes).
const STATIC_ASSET = /\.(svg|png|jpg|jpeg|gif|webp|ico|css|js|map|woff|woff2|ttf|webmanifest)$/i;

function consumerClass(ua) {
  const u = (ua || "").toLowerCase();
  if (u.includes("opencode")) return "harness_opencode";
  if (u.includes("claude")) return "harness_claude";
  if (u.includes("antigravity")) return "harness_antigravity";
  if (/chatgpt|openai|oai-searchbot|perplexity|cursor/.test(u)) return "assistant";
  if (/python|httpx|curl|wget|node|undici|bun|go-http|axios|requests|urllib/.test(u)) return "script";
  if (/bot|crawl|spider|slurp|headless|googlebot|bingbot/.test(u)) return "crawler";
  if (/mozilla|chrome|safari|firefox|edge/.test(u)) return "browser";
  return "unclassified";
}

function fileTypeFor(pathname) {
  if (pathname === "/llms.txt" || pathname === "/llms-full.txt") return pathname.slice(1);
  if (pathname.endsWith(".md")) return "markdown";
  if (pathname.endsWith(".json")) return "json";
  return "html";
}

export async function onRequest({ request, env, next }) {
  const url = new URL(request.url);
  if (url.hostname === "www.ga4mcp.com") {
    url.hostname = "ga4mcp.com";
    return Response.redirect(url.toString(), 301);
  }
  const res = await next();
  try {
    if (env && env.GA4MCP_EVENTS && !STATIC_ASSET.test(url.pathname)) {
      const h = request.headers;
      const cf = request.cf || {};
      const ua = h.get("user-agent") || "";
      env.GA4MCP_EVENTS.writeDataPoint({
        indexes: [consumerClass(ua)],
        blobs: [
          url.pathname,
          request.method,
          ua,
          h.get("accept") || "",
          h.get("referer") || "",
          cf.asOrganization || "",
          cf.country || "",
          cf.colo || "",
          fileTypeFor(url.pathname),
          res.headers.get("content-type") || "",
          String(res.status),
        ],
        doubles: [
          cf.asn || 0,
          res.status,
          h.get("if-none-match") ? 1 : 0,
        ],
      });
    }
  } catch {
    // telemetry must never break serving
  }
  return res;
}
