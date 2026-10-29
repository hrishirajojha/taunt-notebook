import { Fragment, forwardRef } from "react";
import { createPortal } from "react-dom";
import { MARGIN_NAMES, asComeback, splitHalf, today } from "../../lib/rabe";

const ROWS = Array.from({ length: 27 }, (_, i) => 96 + 22 * (i + 1) - 1);
const TORN = "M0 0 H381 V5 L372 9 L363 4 L352 10 L341 5 L330 9 L318 3 L307 8 L296 4 L284 10 L273 5 L262 9 L250 3 L239 8 L228 4 L216 10 L205 5 L194 9 L182 4 L171 8 L160 3 L148 9 L137 5 L126 10 L114 4 L103 8 L92 3 L80 9 L69 5 L58 10 L46 4 L35 8 L24 3 L12 9 L0 5 Z";

const CardEntry = ({ e }) => {
  const [a, b] = splitHalf(e.line);
  return (
    <div className="card-entry">
      <div className="card-name">{MARGIN_NAMES[e.character] || e.character}</div>
      <div>
        <p>
          {a}{" "}
          {e.cut ? b.split(" ").map((w, k) => <Fragment key={k}><span className="cw">{w}<i /></span>{" "}</Fragment>) : b}
        </p>
        {e.cut && <p className="card-comeback">{asComeback(e.comeback)}</p>}
      </div>
    </div>
  );
};

export const ShareCard = forwardRef(({ dream, entries, panna }, ref) =>
  createPortal(
    <div className="card-holder" aria-hidden="true">
      <div className="card" ref={ref} data-testid="share-card">
        <div className="card-paper">
          {ROWS.map((top) => <div key={top} className="card-rule" style={{ top }} />)}
          <div className="card-band" />
          <div className="card-margin" />
          <svg className="card-torn" viewBox="0 0 381 10" preserveAspectRatio="none"><path d={TORN} fill="#8B7355" /></svg>
          <div className="card-date">
            <div className="card-date-brand">rabe gaiter</div>
            <div>Date: <span className="card-val">{today()}</span></div>
            <div>Panna: <span className="card-val">{panna}</span></div>
          </div>
          <div className="card-title">Tippadi Register</div>
          <div className="card-lines">
            <p>Sapna: {dream}</p>
            {entries.map((e) => <CardEntry key={e.character} e={e} />)}
          </div>
          <div className="card-footer">rabe gaiter · @iamparitoshanand · built on Emergent</div>
        </div>
      </div>
    </div>,
    document.body
  )
);
