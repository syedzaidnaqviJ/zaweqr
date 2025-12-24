
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional
from urllib.parse import quote

import requests
import streamlit as st


# -----------------------------
# Core: API QR generation
# -----------------------------
def generate_qr_code(text: str, dark: str, light: str, size: int, margin: int, ec_level: str) -> bytes:
    """
    Generate a QR code by calling the QuickChart API.
    """
    params = {
        "text": quote(text, safe=""),
        "dark": dark.lstrip("#"),
        "light": light.lstrip("#"),
        "size": str(size),
        "margin": str(margin),
        "ecLevel": ec_level,
        "format": "png",
    }
    base_url = "https://quickchart.io/qr"
    response = requests.get(base_url, params=params, timeout=15)
    if response.status_code != 200:
        raise RuntimeError(f"API request failed with status {response.status_code}: {response.text[:200]}")
    return response.content


# -----------------------------
# Helpers
# -----------------------------
HEX_RE = re.compile(r"^#([0-9a-fA-F]{6})$")


def is_valid_hex_color(value: str) -> bool:
    return bool(HEX_RE.match(value.strip()))


def normalize_text(text: str) -> str:
    return (text or "").strip()


def looks_like_url(text: str) -> bool:
    t = text.lower().strip()
    return t.startswith("http://") or t.startswith("https://") or t.startswith("www.")


@dataclass
class QRSettings:
    text: str
    dark: str
    light: str
    size: int
    margin: int
    ec_level: str


def inject_css() -> None:
    st.markdown(
        """
<style>
/* --------- Global / Layout --------- */
:root{
  --card-bg: rgba(255,255,255,0.80);
  --card-border: rgba(0,0,0,0.06);
  --muted: rgba(15, 23, 42, 0.65);
}

.stApp{
  background: radial-gradient(1200px 600px at 10% 0%, rgba(99,102,241,0.12), transparent 55%),
              radial-gradient(900px 500px at 90% 20%, rgba(16,185,129,0.10), transparent 60%),
              linear-gradient(180deg, rgba(2,6,23,0.02), rgba(2,6,23,0.00));
}

.block-container{
  padding-top: 1.2rem;
  padding-bottom: 1.6rem;
  max-width: 860px;
}

h1,h2,h3 { letter-spacing: -0.02em; }

/* --------- Card --------- */
.cz-card{
  background: var(--card-bg);
  border: 1px solid var(--card-border);
  border-radius: 18px;
  padding: 18px 18px 14px 18px;
  box-shadow: 0 10px 30px rgba(2,6,23,0.06);
  backdrop-filter: blur(10px);
}

.cz-title{
  display:flex;
  align-items:center;
  justify-content:center;
  gap:10px;
  margin-top: 0.2rem;
  margin-bottom: 0.3rem;
}

.cz-subtitle{
  text-align:center;
  color: var(--muted);
  margin-top: 0;
  margin-bottom: 1rem;
  font-size: 0.98rem;
  line-height: 1.4;
}

.cz-badge{
  display:inline-block;
  padding: 6px 10px;
  border-radius: 999px;
  background: rgba(99,102,241,0.10);
  border: 1px solid rgba(99,102,241,0.16);
  color: rgba(30,41,59,0.92);
  font-size: 0.82rem;
}

/* --------- Inputs --------- */
.cz-help{
  color: var(--muted);
  font-size: 0.86rem;
  margin-top: -0.35rem;
}

div.stButton > button, div.stDownloadButton > button{
  width: 100%;
  border-radius: 12px;
  padding: 0.65rem 0.9rem;
  font-weight: 600;
}

div.stButton > button{
  background: linear-gradient(135deg, rgba(99,102,241,0.95), rgba(79,70,229,0.95));
  border: none;
  color: white;
  box-shadow: 0 10px 22px rgba(79,70,229,0.20);
}

div.stButton > button:hover{
  filter: brightness(1.03);
  transform: translateY(-1px);
}

div.stDownloadButton > button{
  background: rgba(2,6,23,0.04);
  border: 1px solid rgba(2,6,23,0.10);
}

/* --------- Preview --------- */
.cz-preview-wrap{
  display:flex;
  align-items:center;
  justify-content:center;
  padding: 14px 0 6px 0;
}

.cz-footer{
  text-align:center;
  color: rgba(2,6,23,0.45);
  font-size: 0.92rem;
  margin-top: 1.1rem;
}

/* --------- Mobile tweaks --------- */
@media (max-width: 640px){
  .block-container { padding-left: 0.9rem; padding-right: 0.9rem; }
  .cz-card { padding: 14px; border-radius: 16px; }
  .cz-subtitle{ font-size: 0.95rem; }
}
</style>
        """,
        unsafe_allow_html=True,
    )


# -----------------------------
# App
# -----------------------------
def main() -> None:
    st.set_page_config(page_title="QR Code Generator", page_icon="🔗", layout="centered")
    inject_css()

    # Header
    st.markdown(
        """
<div class="cz-title">
  <h1 style="margin:0;">ZAWEQR</h1>
</div>
<p class="cz-subtitle">
  Paste any link or text, customize colors, and download instantly.
  <span class="cz-badge">Fast • Simple • Mobile Friendly</span>
</p>
        """,
        unsafe_allow_html=True,
    )

    # State defaults
    if "qr_last_png" not in st.session_state:
        st.session_state.qr_last_png = None
    if "qr_last_name" not in st.session_state:
        st.session_state.qr_last_name = "qr_code.png"

    # Main card
    st.markdown('<div class="cz-card">', unsafe_allow_html=True)

    # Input (full width, mobile friendly)
    text = st.text_input(
        "Text or URL",
        value="",
        placeholder="https://example.com  or  any text…",
        help="Tip: For best scan results, keep strong contrast between QR and background.",
    )
    st.markdown('<div class="cz-help">Example: https://ogroupacademy.com</div>', unsafe_allow_html=True)

    # Controls
    c1, c2 = st.columns(2)
    with c1:
        qr_colour = st.color_picker("QR Color", value="#111827")  # deep slate
    with c2:
        bg_colour = st.color_picker("Background", value="#FFFFFF")

    c3, c4 = st.columns(2)
    with c3:
        size = st.slider("Size", min_value=160, max_value=900, value=360, step=20)
    with c4:
        margin = st.slider("Quiet Zone (Margin)", min_value=0, max_value=12, value=4, step=1)

    ec_level = st.radio(
        "Error Correction",
        options=["L", "M", "Q", "H"],
        index=1,
        horizontal=True,
        help="Higher levels improve scan reliability (best when adding designs or printing small).",
    )

    auto_preview = st.toggle(
        "Live Preview (Auto Generate)",
        value=True,
        help="If enabled, QR regenerates automatically when you change settings.",
    )

    # Buttons row
    b1, b2 = st.columns([1.2, 1])
    with b1:
        generate_clicked = st.button("Generate QR Code", use_container_width=True)
    with b2:
        clear_clicked = st.button("Clear", use_container_width=True)

    if clear_clicked:
        st.session_state.qr_last_png = None
        st.session_state.qr_last_name = "qr_code.png"
        st.rerun()

    # Validate
    cleaned_text = normalize_text(text)

    def should_generate() -> bool:
        if generate_clicked:
            return True
        if auto_preview and cleaned_text:
            return True
        return False

    # Generate
    if should_generate():
        # Minimal validation
        if not cleaned_text:
            st.warning("Please enter a URL or text to generate a QR code.")
        elif not is_valid_hex_color(qr_colour) or not is_valid_hex_color(bg_colour):
            st.error("Please pick valid hex colors for QR and background.")
        else:
            # Friendly normalization for common URLs
            payload_text = cleaned_text
            if payload_text.lower().startswith("www."):
                payload_text = "https://" + payload_text

            try:
                png_bytes = generate_qr_code(
                    text=payload_text,
                    dark=qr_colour,
                    light=bg_colour,
                    size=size,
                    margin=margin,
                    ec_level=ec_level,
                )
                st.session_state.qr_last_png = png_bytes

                # Name file based on input type (nice UX)
                if looks_like_url(payload_text):
                    st.session_state.qr_last_name = "qr_link.png"
                else:
                    st.session_state.qr_last_name = "qr_text.png"

            except requests.Timeout:
                st.error("The QR service took too long to respond. Please try again.")
            except Exception as exc:
                st.error(f"Could not generate QR code: {exc}")

    # Preview + download (show last generated)
    if st.session_state.qr_last_png:
        st.markdown('<div class="cz-preview-wrap">', unsafe_allow_html=True)
        st.image(st.session_state.qr_last_png, caption="Preview", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.download_button(
            label="Download PNG",
            data=st.session_state.qr_last_png,
            file_name=st.session_state.qr_last_name,
            mime="image/png",
            use_container_width=True,
        )
    else:
        st.info("Enter text above to see a live preview (or tap Generate).")

    st.markdown("</div>", unsafe_allow_html=True)  # end card

    # Footer
    st.markdown(
        """
<div class="cz-footer">
  <hr style="opacity:0.25; margin: 1.2rem 0 0.8rem 0;">
  Built with love ❤️ by <b>Syed Zaid Naqvi</b>
</div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
