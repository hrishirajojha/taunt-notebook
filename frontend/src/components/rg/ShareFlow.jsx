import { useEffect, useRef, useState } from "react";
import { toPng } from "html-to-image";
import { FALLBACK } from "../../lib/rabe";
import { Pill } from "./Signature";

const nextFrame = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));

const FONT_CSS = "/fonts/fonts.css";
let fontCssPromise = null;
const toDataUrl = (blob) => new Promise((r) => { const fr = new FileReader(); fr.onload = () => r(fr.result); fr.readAsDataURL(blob); });
const embedFonts = () => {
  if (!fontCssPromise) {
    fontCssPromise = (async () => {
      let css = await (await fetch(FONT_CSS)).text();
      const files = [...new Set(css.match(/[\w-]+\.woff2/g) || [])];
      await Promise.all(files.map(async (f) => { css = css.split(`'${f}'`).join(`'${await toDataUrl(await (await fetch(`/fonts/${f}`)).blob())}'`); }));
      return css;
    })().catch(() => { fontCssPromise = null; return undefined; });
  }
  return fontCssPromise;
};

const fitCard = (node) => {
  const recap = node.querySelector(".share-card .recap");
  const limit = node.querySelector(".export-footer").getBoundingClientRect().top - 10;
  for (let k = 1; recap && k > 0.5 && recap.getBoundingClientRect().bottom > limit; ) {
    k -= 0.05;
    node.style.setProperty("--fit", k.toFixed(2));
  }
};

const svgsReady = (node) =>
  Promise.all([...node.querySelectorAll("svg")].map((s) => new Promise((r) => (s.getBBox ? r() : setTimeout(r, 30)))));

export default function ShareFlow({ children, bg, fileName, onClose }) {
  const ref = useRef(null);
  const [url, setUrl] = useState(null);
  const [err, setErr] = useState("");
  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        await document.fonts.ready;
        await svgsReady(ref.current);
        await nextFrame();
        fitCard(ref.current);
        const opts = { width: 405, height: 720, pixelRatio: 1080 / 405, backgroundColor: bg, cacheBust: true };
        await toPng(ref.current, opts);
        const u = await toPng(ref.current, opts);
        if (alive) setUrl(u);
      } catch {
        if (alive) setErr(FALLBACK);
      }
    })();
    return () => {
      alive = false;
    };
  }, [bg]);

  const save = async () => {
    const blob = await (await fetch(url)).blob();
    const file = new File([blob], fileName, { type: "image/png" });
    if (window.matchMedia("(pointer: coarse)").matches && navigator.canShare?.({ files: [file] })) {
      try {
        await navigator.share({ files: [file], title: "Rabe Gaiter" });
        return;
      } catch (e) {
        if (e?.name === "AbortError") return;
      }
    }
    const a = document.createElement("a");
    a.href = url;
    a.download = fileName;
    document.body.appendChild(a);
    a.click();
    a.remove();
  };

  return (
    <>
      <div className="export-wrap" aria-hidden="true">
        <div className="export" ref={ref} style={{ background: bg }} data-testid="export-node">
          {children}
          <p className="export-footer">rabe gaiter · @iamparitoshanand · built on Emergent</p>
        </div>
      </div>
      <div className="share-overlay" role="dialog" aria-modal="true" aria-label="share preview" data-testid="share-overlay" onClick={(e) => e.stopPropagation()}>
        <div className="share-box">
          {url ? <img src={url} alt="share card preview" data-testid="share-preview" /> : <p className="pixel" data-testid="share-status">{err || "PHOTO BAN RAHI HAI..."}</p>}
          <div className="share-btns">
            <Pill variant="lime" disabled={!url} onClick={save} data-testid="share-save">SHARE / SAVE</Pill>
            <Pill variant="cream" onClick={onClose} data-testid="share-close">band kar</Pill>
          </div>
        </div>
      </div>
    </>
  );
}
