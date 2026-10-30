import { C } from "../../lib/rabe";

export { Title } from "./Title";

export const FormAlert = ({ text, testId }) => (
  <div className="form-alert" role="alert" data-testid={testId}>
    <svg className="fa-arrow" viewBox="0 0 60 70" aria-hidden="true">
      <path d="M38 66 C 18 56, 14 36, 26 10" fill="none" stroke={C.ink} strokeWidth="5" strokeLinecap="round" />
      <path d="M12 20 L26 6 L36 24" fill="none" stroke={C.ink} strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
    <span className="stk fa-stk" style={{ "--bg": C.magenta, "--rot": "-4deg" }}>{text}</span>
  </div>
);

export const HomeFooter = () => (
  <p className="home-footer" data-testid="home-footer">
    made by <a href="https://www.instagram.com/iamparitoshanand/" target="_blank" rel="noopener noreferrer" data-testid="footer-instagram">paritosh</a>
    {" · "}built with <a href="https://emergent.sh" target="_blank" rel="noopener noreferrer" data-testid="footer-emergent">emergent</a>
  </p>
);
