"""Jelly scroll: cards stretch while you scroll, then wobble back into shape."""
import streamlit as st

CODE = """
<style>
[class*="st-key-card_"], .st-key-hero, .banner, .tip, .info, .fact, .how>div, .about>div,
.scan-card, .macro, .kcal, [data-testid="stChatMessage"] {
  scale: calc(1 - var(--jelly, 0) * .5) calc(1 + var(--jelly, 0));
}
</style>
<script>
(() => {
  if (window.nutriJelly) return;              // Streamlit reruns: start only once
  window.nutriJelly = true;
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const STRENGTH = 0.0012, MAX = 0.07;        // how much it stretches
  const STIFF = 0.14, DAMP = 0.82;            // how it wobbles
  const last = new WeakMap();
  let push = 0, value = 0, speed = 0, running = false;

  function tick() {
    push *= 0.85;
    speed = (speed + (push - value) * STIFF) * DAMP;
    value += speed;
    const still = Math.abs(value) + Math.abs(speed) + Math.abs(push) < 0.001;
    if (still) { value = speed = push = 0; running = false; }
    document.documentElement.style.setProperty("--jelly", value.toFixed(4));
    if (!still) requestAnimationFrame(tick);
  }

  document.addEventListener("scroll", e => {  // capture: Streamlit scrolls an inner box
    const el = e.target === document ? document.scrollingElement : e.target;
    const y = el.scrollTop;
    const moved = Math.abs(y - (last.get(el) ?? y));
    last.set(el, y);
    push = Math.min(MAX, Math.max(push, moved * STRENGTH));
    if (!running) { running = true; requestAnimationFrame(tick); }
  }, { capture: true, passive: true });
})();
</script>
"""


def scroll():
    """Turn the effect on. Needs a Streamlit version whose st.html can run scripts."""
    try:
        st.html(CODE, unsafe_allow_javascript=True)
    except TypeError:
        pass  # older Streamlit: the app works as before, without the effect
