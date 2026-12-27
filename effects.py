"""Scanning line over the food photo, and calories that count up."""
import streamlit as st

CODE = """
<style>
/* A light sweeps the photo only while the scanner's spinner is showing */
.stApp:has([data-testid="stSpinner"]) .st-key-panel_scan_in :is([data-testid="stImage"], [data-testid="stCameraInput"]) {
  position: relative; overflow: hidden; border-radius: 12px;
}
.stApp:has([data-testid="stSpinner"]) .st-key-panel_scan_in :is([data-testid="stImage"], [data-testid="stCameraInput"])::after {
  content: ""; position: absolute; left: 0; right: 0; top: -70px; height: 70px; pointer-events: none;
  background: linear-gradient(to bottom, transparent, rgba(77,179,124,.45));
  border-bottom: 3px solid #4DB37C;
  animation: nutri-sweep 1.8s ease-in-out infinite alternate;
}
@keyframes nutri-sweep { to { top: 100%; } }
@media (prefers-reduced-motion: reduce) {
  .st-key-panel_scan_in ::after { animation: none !important; display: none; }
}
</style>
<script>
(() => {
  if (window.nutriCount) return;
  window.nutriCount = true;
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  function countUp(el) {
    const end = Number(el.textContent);
    if (el.dataset.counted || !Number.isFinite(end)) return;
    el.dataset.counted = "1";
    const start = performance.now();
    function step(now) {
      const t = Math.min(1, (now - start) / 900);
      el.textContent = Math.round(end * (1 - Math.pow(1 - t, 3)));   // fast, then gentle
      if (t < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  const find = () => document.querySelectorAll(".kcal b").forEach(countUp);
  new MutationObserver(find).observe(document.body, { childList: true, subtree: true });
  find();
})();
</script>
"""


def on():
    try:
        st.html(CODE, unsafe_allow_javascript=True)
    except TypeError:
        pass  # older Streamlit: the app works as before
