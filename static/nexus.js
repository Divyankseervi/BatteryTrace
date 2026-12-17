"use strict";
/* Compatibility for bookmarked links from the retired Nexus console. */
(() => {
  const [path, query = ""] = location.hash.replace(/^#\/?/, "").split("?");
  const route = {overview:"overview",registry:"assets",recall:"recall",audit:"ledger",architecture:"lab"}[path] || "overview";
  location.replace("/#/" + route + (query ? "?" + query : ""));
})();
