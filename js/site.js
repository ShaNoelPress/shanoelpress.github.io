(function () {
  var nodes = document.querySelectorAll("[data-link-key]");
  if (!nodes.length) return;

  fetch("/data/links.json", { credentials: "same-origin" })
    .then(function (res) {
      if (!res.ok) throw new Error("links unavailable");
      return res.json();
    })
    .then(function (links) {
      nodes.forEach(function (node) {
        var key = node.getAttribute("data-link-key");
        var entry = links[key];
        if (!entry) return;
        var url = entry.url;
        if (url) {
          if (node.tagName === "A") {
            node.setAttribute("href", url);
            node.hidden = false;
          }
        } else if (node.tagName === "A") {
          node.hidden = true;
        }
      });
    })
    .catch(function () {
      /* Keep the hrefs baked in at build time. */
    });
})();
