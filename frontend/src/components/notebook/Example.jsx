import { C, EXAMPLE, slug } from "../../lib/rabe";
import { Washi } from "./Marks";
import { CharSticker } from "./Characters";

export const ExampleRegister = () => (
  <div className="example" data-testid="example-register">
    <div className="mini-sticky" data-testid="example-sticky">
      <Washi c={C.cyan} r={-6} />
      example hai, tera wala yahan aayega
    </div>
    <p className="row">Sapna: shayar</p>
    <div className="gap" />
    {EXAMPLE.map((e, i) => (
      <div className="entry" key={e.character} data-testid={`example-entry-${slug(e.character)}`}>
        <div className="entry-mark"><CharSticker name={e.character} tilt={i % 2 ? 4 : -4} /></div>
        <p className="entry-line">{e.character}: {e.line}</p>
      </div>
    ))}
  </div>
);
