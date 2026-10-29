import { useCallback, useEffect, useRef, useState } from "react";
import { C, CHAR_COLOR, damageOf, fightDone, frameFor, mostSavage, slug } from "../../lib/rabe";
import ShareFlow from "./ShareFlow";
import { Face } from "./Faces";
import { ShareCard } from "./FightParts";
import FightSlide, { WaitSlide } from "./FightSlide";
import { Loading } from "./Loading";
import { Frame, MemeText, Pill, ProgressBars, Sticker } from "./Signature";

const Intro = ({ settings, chars, total, zz, onNext }) => (
  <section className="slide intro-slide" style={{ background: C.magenta }} data-testid="slide-intro">
    <Frame zz={C.marigold} size={zz} />
    <div className="slide-inner">
      <ProgressBars total={total} current={0} />
      <div className="intro-body">
        <p className="pixel round" data-testid="intro-round-label">READY?</p>
        <p className="tera">TERA SAPNA:</p>
        <MemeText as="h2" className="intro-dream" style={{ "--lw": Math.max(5, ...settings.dream.split(/\s+/).map((w) => w.length)) }} data-testid="intro-dream">{settings.dream}</MemeText>
        <div className="intro-faces">
          <div className="face-row">
            {chars.map((c) => <Face key={c} name={c} size={64} />)}
          </div>
          <Sticker bg={C.lime} rot={7} className="ready" data-testid="ready-sticker">{chars.length} log ready hain</Sticker>
        </div>
        <p className="ab-dekh">ab dekh kaun kya bolega</p>
        <div className="intro-cta">
          <Pill className="pill-xl intro-pill" onClick={onNext} data-testid="fight-button">FIGHT →</Pill>
          <p className="intro-help" data-testid="intro-help">har insaan se ek chhoti si ladai. jawab chun, bolti band kar 🥊</p>
        </div>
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

const Summary = ({ list, picks, settings, total, zz, onHome, onRegenAll, onShare }) => {
  const ready = list.filter((x) => x.fight);
  const fights = ready.map((x) => x.fight);
  const pk = (f) => picks[f.character] || [];
  const finished = fights.filter((f) => fightDone(f, pk(f)));
  const lost = finished.find((f) => f.outcome === "lose");
  const won = finished.filter((f) => f.outcome !== "lose").length;
  const flawless = fights.length > 0 && won === fights.length;
  const damage = fights.reduce((n, f) => n + damageOf(f, pk(f)), 0);
  const savage = fights.reduce((n, f) => n + pk(f).filter((k) => k === "savage").length, 0);
  const allTaunts = fights.flatMap((f) => f.rounds.map((r) => r.taunt));
  const paisa = allTaunts.reduce((n, t) => n + (t.match(/paisa/gi) || []).length, 0);
  const paisaFace = fights.find((f) => f.rounds.some((r) => /paisa/i.test(r.taunt)))?.character;
  const top = fights.length ? mostSavage(fights, settings.savage_level) : list[0].character;
  const first = list[0].character;
  return (
    <section className="slide summary-slide" style={{ background: C.ink }} data-testid="slide-summary">
      <Frame zz={C.marigold} size={zz} />
      <div className="slide-inner">
        <ProgressBars total={total} current={total - 1} />
        <div className="sum-body">
          <div className="sum-left">
            <p className="pixel victory" data-testid="victory-label">{flawless ? "FLAWLESS VICTORY" : "CLOSE FIGHT"}</p>
            <h2 className="sum-title">TERI TIPPADI<span>WRAPPED 2026</span></h2>
          </div>
          <div className="stats">
            <Stat face={top} label="sabse savage" value={top.toLowerCase()} testId="stat-savage" />
            {paisa > 0 && <Stat face={paisaFace} label={'"paisa" bola gaya'} value={`${paisa} baar`} testId="stat-paisa" />}
            <Stat face={first} label="total damage" value={damage} testId="stat-damage" />
            <Stat face={list[list.length - 1].character} label="savage jawab chune" value={`${savage}/${fights.reduce((n, f) => n + f.rounds.length, 0)}`} testId="stat-savage-count" />
            {lost && <Stat face={lost.character} label="haare" value={lost.character.toLowerCase()} testId="stat-haare" />}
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

export default function Story({ fights, settings, zz, wide, onHome, onRegenAll, onUpdate }) {
  const list = settings.characters.filter((c) => fights[c]?.status !== "failed").map((c) => ({ character: c, fight: fights[c]?.fight }));
  const total = list.length + 2;
  const [idx, setIdx] = useState(0);
  const [picks, setPicks] = useState({});
  const [share, setShare] = useState(null);
  const [hot, setHot] = useState(false);
  const touch = useRef(null);
  const go = useCallback((d) => {
    setHot(false);
    setIdx((i) => Math.min(total - 1, Math.max(0, i + d)));
  }, [total]);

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
    if (wide || e.target.closest("button, a, input, .recap-wrap")) return;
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

  const cur = list[Math.min(idx, total - 1) - 1];
  let slide;
  if (idx === 0) slide = <Intro settings={settings} chars={list.map((x) => x.character)} total={total} zz={zz} onNext={() => go(1)} />;
  else if (cur && !cur.fight && idx === 1) slide = <Loading zz={zz} characters={list.map((x) => x.character)} />;
  else if (cur && !cur.fight) slide = <WaitSlide character={cur.character} index={idx} total={total} zz={zz} />;
  else if (cur) {
    const c = cur.character;
    slide = (
      <FightSlide
        key={`${c}-${cur.fight.rounds[0].taunt}`}
        fight={cur.fight}
        picks={picks[c] || []}
        onPick={(k) => setPicks((p) => ({ ...p, [c]: [...(p[c] || []), k] }))}
        index={idx}
        total={total}
        settings={settings}
        zz={zz}
        isLast={idx === total - 2}
        nextName={list[idx]?.character}
        onKo={setHot}
        onNext={() => go(1)}
        onUpdate={(f) => { setPicks((p) => ({ ...p, [c]: [] })); onUpdate(c, f); }}
        onShare={() => setShare({ kind: "char", c })}
      />
    );
  } else slide = <Summary list={list} picks={picks} settings={settings} total={total} zz={zz} onHome={onHome} onRegenAll={onRegenAll} onShare={() => setShare({ kind: "summary" })} />;

  let exportNode = null;
  if (share?.kind === "char") {
    const f = fights[share.c].fight;
    exportNode = (
      <ShareFlow bg={CHAR_COLOR[f.character]} fileName={`rabe-gaiter-${slug(settings.dream)}-${slug(f.character)}.png`} onClose={() => setShare(null)}>
        <ShareCard fight={f} picks={picks[f.character] || []} />
      </ShareFlow>
    );
  } else if (share?.kind === "summary") {
    exportNode = (
      <ShareFlow bg={C.ink} fileName={`rabe-gaiter-${slug(settings.dream)}-wrapped.png`} onClose={() => setShare(null)}>
        <Summary list={list} picks={picks} settings={settings} total={total} zz={26} onHome={() => {}} onRegenAll={() => {}} />
      </ShareFlow>
    );
  }

  const slideBg = idx === 0 ? C.magenta : cur ? CHAR_COLOR[cur.character] : C.ink;
  const f = frameFor(slideBg);
  return (
    <main className="story" style={{ background: slideBg }} data-testid="story-screen">
      <Frame zz={f.zz} size={zz} className="story-frame" />
      <div className="story-card" onClick={tap} onTouchStart={onTouchStart} onTouchEnd={onTouchEnd} data-testid="story-card">
        {slide}
        <button type="button" className="close-x" onClick={onHome} aria-label="close, wapas ghar" data-testid="close-story">×</button>
      </div>
      <button type="button" className="nav-arrow nav-prev" onClick={() => go(-1)} disabled={idx === 0} aria-label="pichla slide" data-testid="nav-prev">‹</button>
      <button type="button" className={`nav-arrow nav-next ${hot ? "hot" : ""}`} onClick={() => go(1)} disabled={idx === total - 1} aria-label="agla slide" data-testid="nav-next">›</button>
      {exportNode}
    </main>
  );
}
