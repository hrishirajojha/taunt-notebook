import { useState } from "react";
import "@/App.css";
import { CHARACTERS, DEFAULT_FORM, FALLBACK, cleanReaction, generate } from "@/lib/rabe";
import { useViewport } from "@/lib/hooks";
import { Paper } from "@/components/notebook/Paper";
import { Logo } from "@/components/notebook/Logo";
import { InputForm } from "@/components/notebook/InputForm";
import { InkBleedDefs, Writing } from "@/components/notebook/Marks";
import { EdgeDecor, LeftDoodles, RightDoodles } from "@/components/notebook/Doodles";
import { ExampleRegister } from "@/components/notebook/Example";
import Register from "@/components/notebook/Register";

const RegisterTitle = () => <h2 className="title-sm" data-testid="register-title">Tippadi Register</h2>;

export default function App() {
  const vp = useViewport();
  const [form, setForm] = useState(DEFAULT_FORM);
  const [note, setNote] = useState("");
  const [result, setResult] = useState(null);
  const [genKey, setGenKey] = useState(0);
  const [screen, setScreen] = useState("input");
  const [dir, setDir] = useState("none");
  const [loading, setLoading] = useState(false);
  const [busyAll, setBusyAll] = useState(false);
  const [allError, setAllError] = useState("");
  const [panna, setPanna] = useState(1);

  const run = async (settings, fromRegister) => {
    const setBusy = fromRegister ? setBusyAll : setLoading;
    setBusy(true);
    setNote("");
    setAllError("");
    try {
      const d = await generate(settings);
      setResult({ reactions: d.reactions.map(cleanReaction), settings });
      setGenKey((k) => k + 1);
      if (!vp.isSpread && !fromRegister) {
        setDir("fwd");
        setScreen("register");
        window.scrollTo(0, 0);
      }
    } catch {
      if (fromRegister) setAllError(FALLBACK);
      else setNote(FALLBACK);
    } finally {
      setBusy(false);
    }
  };

  const submit = () => {
    const dream = form.dream.trim();
    if (!dream) return setNote("pehle sapna toh likh, phir taane aayenge.");
    if (!form.characters.length) return setNote("kam se kam ek banda toh chun.");
    const characters = CHARACTERS.filter((c) => form.characters.includes(c));
    return run({ ...form, dream, characters }, false);
  };

  const fresh = () => {
    setForm(DEFAULT_FORM);
    setResult(null);
    setNote("");
    setAllError("");
    setPanna((p) => p + 2);
    if (!vp.isSpread) {
      setDir("back");
      setScreen("input");
      window.scrollTo(0, 0);
    }
  };

  const mobileExample = !vp.isSpread && !result ? (
    <>
      <div className="gap" />
      <ExampleRegister />
    </>
  ) : null;

  const inputPage = (
    <Paper key="input" id="input-page" title={<Logo />} panna={panna} minRows={vp.minRows} footer={!vp.isSpread} decor={<LeftDoodles />} className={`left turn-${dir}`}>
      <InputForm form={form} setForm={setForm} onSubmit={submit} loading={loading} note={note} setNote={setNote} after={mobileExample} />
    </Paper>
  );

  const registerBody = loading ? (
    <Writing text="ruk, likh raha hu..." testId="register-loading" />
  ) : result ? (
    <Register key={genKey} result={result} panna={panna + 1} busyAll={busyAll} allError={allError} onNew={fresh} onRegenAll={() => run(result.settings, true)} />
  ) : (
    <ExampleRegister />
  );

  const registerPage = (
    <Paper key="register" id="register-page" title={<RegisterTitle />} panna={panna + 1} minRows={vp.minRows} decor={<RightDoodles />} className={`right turn-${dir}`}>
      {registerBody}
    </Paper>
  );

  return (
    <main className={`desk ${vp.isSpread ? "spread-desk" : "single"}`} data-testid="desk">
      <InkBleedDefs />
      {vp.isSpread ? (
        <div className="spread">
          {inputPage}
          {registerPage}
          <span className="spine" aria-hidden="true" />
        </div>
      ) : screen === "register" && result ? registerPage : inputPage}
      <EdgeDecor spread={vp.isSpread} />
    </main>
  );
}
