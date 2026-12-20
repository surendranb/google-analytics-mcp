// One host only. A _redirects rule cannot match a hostname on Cloudflare Pages,
// so www.ga4mcp.com served a full copy of the site. Send it to the apex domain.
export async function onRequest({ request, next }) {
  const url = new URL(request.url);
  if (url.hostname === "www.ga4mcp.com") {
    url.hostname = "ga4mcp.com";
    return Response.redirect(url.toString(), 301);
  }
  return next();
}
