"""Scanning line, calorie count-up, growing macro bar and bouncing food loader."""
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
/* Macro bar grows into place */
.split i { animation: nutri-grow .9s ease-out; }
@keyframes nutri-grow { from { width: 0; } }
/* Two bouncing foods beside every "please wait" message */
[data-testid="stSpinner"]::before, [data-testid="stSpinner"]::after {
  display: inline-block; font-size: 1.6rem; margin-right: .5rem; animation: nutri-hop .6s ease-in-out infinite alternate;
}
[data-testid="stSpinner"]::before { content: "🍎"; }
[data-testid="stSpinner"]::after { content: "🥕"; animation-delay: .3s; }
@keyframes nutri-hop { to { transform: translateY(-10px) rotate(12deg); } }
@media (prefers-reduced-motion: reduce) {
  .split i, [data-testid="stSpinner"]::before, [data-testid="stSpinner"]::after { animation: none !important; }
}
/* Home plate turns on hover; card icons wiggle */
.hero-art > svg:first-child { transition: rotate 1.2s ease; }
.hero-art:hover > svg:first-child { rotate: 25deg; }
[class*="st-key-card_"]:hover .icon { animation: nutri-wiggle .5s ease; }
@keyframes nutri-wiggle { 30% { rotate: -12deg; } 70% { rotate: 10deg; } }
@media (prefers-reduced-motion: reduce) {
  .hero-art > svg:first-child, [class*="st-key-card_"] .icon { transition: none !important; animation: none !important; rotate: none !important; }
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
  // Cards lean towards the mouse (computers only)
  if (matchMedia("(hover: hover)").matches) {
    let card = null;
    document.addEventListener("pointermove", e => {
      const now = e.target.closest('[class*="st-key-card_"]');
      if (card && card !== now) card.style.transform = "";
      card = now;
      if (!card) return;
      const r = card.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      card.style.transform = `perspective(700px) rotateX(${-y * 8}deg) rotateY(${x * 8}deg) translateY(-4px)`;
    }, { passive: true });
  }
})();
</script>
"""


def on():
    try:
        st.html(CODE, unsafe_allow_javascript=True)
    except TypeError:
        pass  # older Streamlit: the app works as before
