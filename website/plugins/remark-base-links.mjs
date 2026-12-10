/**
 * Prefix internal absolute links with the locale (when the page is translated)
 * and with the Astro `base` path.
 *
 * Authors write `/getting-started/quickstart/` in every locale. On a page under
 * `content/docs/en/`, the build emits `/openoju/en/getting-started/quickstart/`;
 * on the root locale it emits `/openoju/getting-started/quickstart/`.
 *
 * Image and asset links are only base-prefixed: screenshots are shared by all
 * locales and must not gain a locale segment.
 */
const LOCALE_DIR = /content[\\/]docs[\\/](en|zh-cn)[\\/]/;
const ASSET = /\.(png|jpe?g|svg|webp|gif|avif|ico|pdf|txt|zip|mp4|webm)$/i;
const NON_CONTENT = ["/api/", "/_astro/", "/screens/", "/brand/", "/favicon"];

function walk(node, fn) {
  fn(node);
  if (Array.isArray(node.children)) {
    for (const child of node.children) walk(child, fn);
  }
}

function isContentLink(url) {
  return (
    url.startsWith("/") &&
    !url.startsWith("//") &&
    !ASSET.test(url) &&
    !NON_CONTENT.some((prefix) => url.startsWith(prefix))
  );
}

export default function remarkBaseLinks(base) {
  const prefix = (base || "").replace(/\/$/, "");

  return (tree, file) => {
    const path = (file?.path || "").replaceAll("\\", "/");
    const match = path.match(LOCALE_DIR);
    const locale = match ? `/${match[1]}` : "";

    walk(tree, (node) => {
      if (
        (node.type === "link" ||
          node.type === "image" ||
          node.type === "definition") &&
        typeof node.url === "string" &&
        node.url.startsWith("/") &&
        !node.url.startsWith("//")
      ) {
        if (
          locale &&
          node.type !== "image" &&
          isContentLink(node.url) &&
          !node.url.startsWith(`${locale}/`)
        ) {
          node.url = `${locale}${node.url}`;
        }
        if (prefix && !node.url.startsWith(`${prefix}/`)) {
          node.url = `${prefix}${node.url}`;
        }
      }
    });
  };
}
