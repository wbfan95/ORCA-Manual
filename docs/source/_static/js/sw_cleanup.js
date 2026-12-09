(function () {
  if (typeof window === "undefined" || !("caches" in window)) return;
  if (window.location.protocol !== "http:" && window.location.protocol !== "https:") return;
  var parts = window.location.pathname.split("/").filter(Boolean);
  if (!parts.length || parts[0].indexOf(".") !== -1) return;
  var prefix = "/" + parts[0];
  var prefixSlash = prefix + "/";
  window.caches.keys().then(function (cacheNames) {
    return Promise.all(cacheNames.map(function (name) {
      return window.caches.open(name).then(function (cache) {
        return cache.keys().then(function (requests) {
          return Promise.all(requests.map(function (req) {
            var pathname = new URL(req.url, window.location.origin).pathname;
            if (pathname === prefix || pathname.indexOf(prefixSlash) === 0) {
              return cache.delete(req);
            }
          }));
        });
      });
    }));
  }).catch(function () {});
})();
