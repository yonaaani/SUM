/* SUM Saliency overlay — injected into every page */
(function () {
  let overlay = null;
  let visible = true;

  function getOrCreateOverlay() {
    if (overlay && document.body.contains(overlay)) return overlay;

    overlay = document.createElement("div");
    overlay.id = "__sum_overlay";
    Object.assign(overlay.style, {
      position:      "fixed",
      top:           "0",
      left:          "0",
      width:         "100vw",
      height:        "100vh",
      pointerEvents: "none",
      zIndex:        "2147483647",
      backgroundSize: "cover",
      backgroundPosition: "top left",
      backgroundRepeat: "no-repeat",
      transition:    "opacity .3s",
    });
    document.body.appendChild(overlay);
    return overlay;
  }

  window.__sumShowHeatmap = function (heatmapDataUrl, opacity = 0.55) {
    const el = getOrCreateOverlay();
    el.style.backgroundImage = `url(${heatmapDataUrl})`;
    el.style.opacity = String(opacity);
    visible = true;

    // Мітка у лівому нижньому куті
    let badge = document.getElementById("__sum_badge");
    if (!badge) {
      badge = document.createElement("div");
      badge.id = "__sum_badge";
      Object.assign(badge.style, {
        position:   "fixed",
        bottom:     "16px",
        left:       "16px",
        zIndex:     "2147483647",
        background: "rgba(0,0,0,.7)",
        color:      "#fff",
        padding:    "6px 10px",
        borderRadius: "6px",
        fontSize:   "12px",
        pointerEvents: "none",
        fontFamily: "monospace",
      });
      document.body.appendChild(badge);
    }
    badge.textContent = "🔍 SUM Saliency active";
    badge.style.display = "block";
  };

  window.__sumToggle = function () {
    if (!overlay) return;
    visible = !visible;
    overlay.style.opacity = visible ? overlay.dataset.opacity || "0.55" : "0";
    const badge = document.getElementById("__sum_badge");
    if (badge) badge.style.display = visible ? "block" : "none";
  };

  window.__sumClear = function () {
    if (overlay) { overlay.remove(); overlay = null; }
    const badge = document.getElementById("__sum_badge");
    if (badge) badge.remove();
  };

  window.__sumMessage = function (msg) {
    if (msg.action === "setOpacity" && overlay) {
      overlay.style.opacity = String(msg.value);
      overlay.dataset.opacity = String(msg.value);
    }
  };
})();
