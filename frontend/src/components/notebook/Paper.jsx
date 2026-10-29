import { today } from "../../lib/rabe";

const BOX = "M12 2 C50 1 100 3 138 2 C146 2 149 8 148 16 L148.5 46 C148 54 144 58 136 58 L14 58.5 C6 58 2 53 2 45 L1.6 14 C2 6 5 2 12 2 Z";

const DateBox = ({ panna, id }) => (
  <div className="datebox-wrap">
    <div className="datebox-label">rabe gaiter</div>
    <div className="datebox">
      <svg viewBox="0 0 150 60" preserveAspectRatio="none" aria-hidden="true">
        <path d={BOX} vectorEffect="non-scaling-stroke" />
      </svg>
      <div className="db-row">Date: <span className="val" data-testid={`${id}-date`}>{today()}</span></div>
      <div className="db-row">Panna: <span className="val" data-testid={`${id}-panna`}>{panna}</span></div>
    </div>
  </div>
);

const Footer = ({ id }) => (
  <p className="footer" data-testid={`${id}-footer`}>
    made by{" "}
    <a className="link tap" href="https://instagram.com/iamparitoshanand" target="_blank" rel="noopener noreferrer" data-testid={`${id}-footer-instagram`}>paritosh</a>
    {" · "}built with{" "}
    <a className="link tap" href="https://emergent.sh" target="_blank" rel="noopener noreferrer" data-testid={`${id}-footer-emergent`}>emergent</a>
  </p>
);

export const Paper = ({ id, title, panna, minRows, className = "", footer = true, decor = null, children }) => (
  <section className={`page ${className}`} style={{ "--rows": minRows }} data-testid={id}>
    {decor}
    <header className="band">
      <DateBox panna={panna} id={id} />
      <div className="band-title">{title}</div>
    </header>
    <div className="lines">
      {children}
      {footer && <Footer id={id} />}
    </div>
  </section>
);
