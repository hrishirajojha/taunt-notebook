import { useEffect, useState } from "react";
import { C } from "../../lib/rabe";
import { Swipe } from "./Marks";

let played = false;
const NS = { vectorEffect: "non-scaling-stroke" };

const Swap = ({ from, to, d }) => (
  <span className="swap" style={{ "--d": `${d}s`, "--d2": `${d + 0.45}s` }}>
    <span>{from}</span>
    <svg className="scrib" viewBox="0 0 60 30" preserveAspectRatio="none" aria-hidden="true">
      <path className="scrib-under" {...NS} pathLength="1" d="M2 15 L9 5 L16 25 L23 5 L30 25 L37 5 L44 25 L51 5 L58 15" />
      <path {...NS} pathLength="1" d="M2 15 L9 5 L16 25 L23 5 L30 25 L37 5 L44 25 L51 5 L58 15" />
    </svg>
    <span className="new">
      {to}
      <svg className="caret" viewBox="0 0 20 12" aria-hidden="true">
        <path {...NS} d="M2 11 L10 2 L18 11" />
      </svg>
    </span>
  </span>
);

const Samjhe = () => (
  <span className="samjhe" aria-hidden="true">
    (samjhe samjhe?)
    <svg className="samjhe-arrow" viewBox="0 0 30 40" preserveAspectRatio="none">
      <path {...NS} d="M20 2 C6 8 4 22 9 37 M3 30 L9 38 L15 31" />
    </svg>
  </span>
);

export const Logo = () => {
  const [animate] = useState(!played);
  useEffect(() => {
    played = true;
  }, []);
  return (
    <>
      <Samjhe />
      <h1 className={`logo ${animate ? "" : "static"}`} aria-label="RABE GAITER" data-testid="app-title" style={{ "--c": C.pink }}>
        <span className="logo-text" aria-hidden="true">
          RA<Swap from="G" to="B" d={0.8} />E <Swap from="B" to="G" d={1.2} />AITER
        </span>
        <Swipe className="logo-swipe" />
      </h1>
    </>
  );
};
