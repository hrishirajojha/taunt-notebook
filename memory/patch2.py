p='/app/frontend/src/components/rg/Home.jsx'
s=open(p).read()
s=s.replace('''  const [screenShake, setScreenShake] = useState(false);''','''  const [screenShake, setScreenShake] = useState(false);
  const [btnNudge, setBtnNudge] = useState(false);''')
s=s.replace('''    if (!settings.dream.trim()) {
      setAlert("dream");
      setNudge((n) => n + 1);
      setNudgeOn(false);
      requestAnimationFrame(() => setNudgeOn(true));
      setTimeout(() => setNudgeOn(false), 760);
      const el = inputRef.current;
      el?.scrollIntoView({ block: "center", behavior: "smooth" });
      el?.focus({ preventScroll: true });
      return;
    }''','''    if (!settings.dream.trim()) {
      const el = inputRef.current;
      el?.focus({ preventScroll: true });
      el?.scrollIntoView({ block: "center", behavior: "smooth" });
      setBtnNudge(true);
      setTimeout(() => setBtnNudge(false), 1500);
      setTimeout(() => {
        setAlert("dream");
        setNudge((n) => n + 1);
        setNudgeOn(true);
        setTimeout(() => setNudgeOn(false), 760);
      }, 320);
      return;
    }''')
s=s.replace('''          <QuickPicks onPick={pick} />''','''          {alert === "dream" && <FormAlert key={`d${nudge}`} text="pehle sapna toh likho bhai 😤" testId="dream-note" />}
          <QuickPicks onPick={pick} />''')
s=s.replace('''          <FacePicker selected={settings.characters} onToggle={toggle} shake={shake} note={note} />''','''          <FacePicker selected={settings.characters} onToggle={toggle} shake={shake} note={note} />
          {alert === "chars" && <FormAlert text="kisi ko toh chuno bhai" testId="chars-note" />}''')
s=s.replace('''          <div className="submit-wrap">
            {alert && <FormAlert key={`${alert}-${nudge}`} text={alert === "dream" ? "pehle sapna toh likho bhai 😤" : "kisi ko toh chuno bhai"} testId={alert === "dream" ? "dream-note" : "chars-note"} />}
            <button type="submit" className="pill pill-black pill-xl" data-testid="generate-button">TIPPADI LAAO →</button>
          </div>''','''          <button type="submit" className={`pill pill-black pill-xl ${btnNudge ? "shake-x" : ""}`} data-testid="generate-button">{btnNudge ? "PEHLE SAPNA LIKHO ↑" : "TIPPADI LAAO →"}</button>''')
open(p,'w').write(s)
print(s.count('FormAlert'), s.count('btnNudge'))
