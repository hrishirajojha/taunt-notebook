import { useCallback, useEffect, useRef, useState } from "react";
import { C, CHAR_COLOR, fmtLikes, frameFor, parseLikes, slug } from "../../lib/rabe";
import ShareFlow from "./ShareFlow";
import { Face } from "./Faces";
import { Frame, MemeText, Pill, ProgressBars, Sticker } from "./Signature";
import CharacterSlide from "./CharacterSlide";

const Intro = ({ settings, total, zz, onNext }) => (
  <section className="slide intro-slide" style={{ background: C.magenta }} data-testid="slide-intro">
    <Frame zz={C.marigold} med={C.teal} size={zz} />
    <div className="slide-inner">
      <ProgressBars total={total} current={0} />
      <div className="intro-body">
        <p className="pixel round" data-testid="round-label">ROUND 1</p>
        <p className="tera">TERA SAPNA:</p>
        <MemeText as="h2" className="intro-dream" style={{ "--lw": Math.max(5, ...settings.dream.split(/\s+/).map((w) => w.length)) }} data-testid="intro-dream">{settings.dream}</MemeText>
        <div className="intro-faces">
          <div className="face-row">
            {settings.characters.map((c) => <Face key={c} name={c} size={64} />)}
          </div>
          <Sticker bg={C.lime} rot={7} className="ready" data-testid="ready-sticker">{settings.characters.length} log ready hain</Sticker>
        </div>
        <p className="ab-dekh">ab dekh kaun kya bolega</p>
        <Pill className="pill-xl intro-pill" onClick={onNext} data-testid="fight-button">FIGHT →</Pill>
      </div>
    </div>
  </section>
);

const Stat = ({ face, label, value, testId }) => (
  <div className="stat" data-testid={testId}>
    <Face name={face} size={56} />
    <div className="stat-txt">
      <span className="stat-label">{label}</span>
      <span className="stat-value">{value}</span>
    </div>
  </div>
);

const Summary = ({ result, revealed, total, zz, onHome, onRegenAll, onShare }) => {
  const rs = result.reactions;
  const paisa = rs.reduce((n, r) => n + (r.line.match(/paisa/gi) || []).length, 0);
  const likes = rs.reduce((n, r) => n + parseLikes(r.taunt_likes) + parseLikes(r.comeback_likes), 0);
  const done = rs.filter((_, i) => revealed.has(i)).length;
  const paisaFace = rs.find((r) => /paisa/i.test(r.line))?.character || rs[0].character;
  return (
    <section className="slide summary-slide" style={{ background: C.ink }} data-testid="slide-summary">
      <Frame zz={C.marigold} med={C.magenta} size={zz} />
      <div className="slide-inner">
        <ProgressBars total={total} current={total - 1} />
        <div className="sum-body">
          <div className="sum-left">
            <p className="pixel victory" data-testid="victory-label">{done === rs.length ? "FLAWLESS VICTORY" : "CLOSE FIGHT"}</p>
            <h2 className="sum-title">TERI TIPPADI<span>WRAPPED 2026</span></h2>
          </div>
          <div className="stats">
            <Stat face={result.most_savage} label="sabse savage" value={result.most_savage.toLowerCase()} testId="stat-savage" />
            {paisa > 0 && <Stat face={paisaFace} label={'"paisa" bola gaya'} value={`${paisa} baar`} testId="stat-paisa" />}
            <Stat face={rs[0].character} label="total likes" value={fmtLikes(likes)} testId="stat-likes" />
            <Stat face={rs[rs.length - 1].character} label="comeback score" value={`${done}/${rs.length}`} testId="stat-score" />
          </div>
          <div className="sum-actions">
            {onShare && <Pill variant="lime" className="pill-xl sum-share" onClick={onShare} data-testid="share-wrapped-button">SHARE WRAPPED</Pill>}
            <p className="sum-links">
              <button type="button" onClick={onHome} data-testid="naya-sapna-button">naya sapna</button>
              <span aria-hidden="true"> · </span>
              <button type="button" onClick={onRegenAll} data-testid="aur-tippadi-button">aur tippadi</button>
            </p>
          </div>
        </div>
      </div>
    </section>
  );
};

export default function Story({ result, settings, zz, wide, onHome, onRegenAll, onUpdate }) {
  const total = result.reactions.length + 2;
  const [idx, setIdx] = useState(0);
  const [revealed, setRevealed] = useState(() => new Set());
  const [share, setShare] = useState(null);
  const touch = useRef(null);
  const go = useCallback((d) => setIdx((i) => Math.min(total - 1, Math.max(0, i + d))), [total]);

  useEffect(() => {
    const k = (e) => {
      if (share || e.target.closest?.("input, textarea")) return;
      if (e.key === "ArrowRight") go(1);
      if (e.key === "ArrowLeft") go(-1);
    };
    window.addEventListener("keydown", k);
    return () => window.removeEventListener("keydown", k);
  }, [go, share]);

  const tap = (e) => {
    if (wide || e.target.closest("button, a, input")) return;
    const box = e.currentTarget.getBoundingClientRect();
    go(e.clientX - box.left > box.width * 0.4 ? 1 : -1);
  };
  const onTouchStart = (e) => { touch.current = e.touches[0].clientX; };
  const onTouchEnd = (e) => {
    if (touch.current == null) return;
    const dx = e.changedTouches[0].clientX - touch.current;
    touch.current = null;
    if (Math.abs(dx) > 50) { e.preventDefault(); go(dx < 0 ? 1 : -1); }
  };

  const ci = idx - 1;
  const r = result.reactions[ci];
  let slide;
  if (idx === 0) slide = <Intro settings={settings} total={total} zz={zz} onNext={() => go(1)} />;
  else if (r) {
    slide = (
      <CharacterSlide
        key={`${ci}-${r.line}`}
        reaction={r}
        index={idx}
        total={total}
        settings={settings}
        zz={zz}
        revealed={revealed.has(ci)}
        onReveal={() => setRevealed((s) => new Set(s).add(ci))}
        onNext={() => go(1)}
        onUpdate={(nr) => { setRevealed((s) => { const n = new Set(s); n.delete(ci); return n; }); onUpdate(ci, nr); }}
        onShare={(isRevealed) => setShare({ kind: "char", ci, revealed: isRevealed })}
      />
    );
  } else slide = <Summary result={result} revealed={revealed} total={total} zz={zz} onHome={onHome} onRegenAll={onRegenAll} onShare={() => setShare({ kind: "summary" })} />;

  let exportNode = null;
  if (share?.kind === "char") {
    const er = result.reactions[share.ci];
    exportNode = (
      <ShareFlow bg={CHAR_COLOR[er.character]} fileName={`rabe-gaiter-${slug(settings.dream)}-${slug(er.character)}.png`} onClose={() => setShare(null)}>
        <CharacterSlide reaction={er} index={share.ci + 1} total={total} settings={settings} zz={26} revealed={share.revealed} onReveal={() => {}} onNext={() => {}} onUpdate={() => {}} />
      </ShareFlow>
    );
  } else if (share?.kind === "summary") {
    exportNode = (
      <ShareFlow bg={C.ink} fileName={`rabe-gaiter-${slug(settings.dream)}-wrapped.png`} onClose={() => setShare(null)}>
        <Summary result={result} revealed={revealed} total={total} zz={26} onHome={() => {}} onRegenAll={() => {}} />
      </ShareFlow>
    );
  }

  const slideBg = idx === 0 ? C.magenta : r ? CHAR_COLOR[r.character] : C.ink;
  const f = frameFor(slideBg);
  return (
    <main className="story" style={{ background: slideBg }} data-testid="story-screen">
      <Frame zz={f.zz} med={f.med} size={zz} className="story-frame" />
      <div className="story-card" onClick={tap} onTouchStart={onTouchStart} onTouchEnd={onTouchEnd} data-testid="story-card">
        {slide}
        <button type="button" className="close-x" onClick={onHome} aria-label="close, wapas ghar" data-testid="close-story">×</button>
      </div>
      <button type="button" className="nav-arrow nav-prev" onClick={() => go(-1)} disabled={idx === 0} aria-label="pichla slide" data-testid="nav-prev">‹</button>
      <button type="button" className="nav-arrow nav-next" onClick={() => go(1)} disabled={idx === total - 1} aria-label="agla slide" data-testid="nav-next">›</button>
      {exportNode}
    </main>
  );
}
