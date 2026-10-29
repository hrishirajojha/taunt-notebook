import re
p='/app/frontend/src/App.css'
s=open(p).read()
DEAD = re.compile(r'\.fp\b|\.fp-|\.mz-|\.mz\b|\.flames|\.chilli|\.washi|\.note\b|\.kk|\.submit-wrap|\.mirchi|\.meds')

def process(css):
    out=[]; i=0; n=len(css)
    while i<n:
        j=css.find('{',i)
        if j==-1:
            out.append(css[i:]); break
        sel=css[i:j]
        # find matching brace
        depth=0; k=j
        while k<n:
            if css[k]=='{': depth+=1
            elif css[k]=='}':
                depth-=1
                if depth==0: break
            k+=1
        body=css[j+1:k]
        st=sel.strip()
        if st.startswith('@media') or st.startswith('@container') or st.startswith('@supports'):
            inner=process(body)
            if inner.strip():
                out.append(sel+'{'+inner+'}')
            else:
                # keep leading whitespace/comments before @
                out.append(sel[:len(sel)-len(sel.lstrip())])
        elif st.startswith('@keyframes'):
            name=st.split()[1]
            if name in ('chillipop','wave','hotshake','flicker'):
                out.append(sel[:len(sel)-len(sel.lstrip())])
            else:
                out.append(sel+'{'+body+'}')
        else:
            sels=[x for x in st.split(',')]
            lead=sel[:len(sel)-len(sel.lstrip())]
            # strip comment prefix from selector for test
            test=re.sub(r'/\*.*?\*/','',st,flags=re.S)
            keep=[x for x in test.split(',') if not DEAD.search(x)]
            if len(keep)==len(test.split(',')):
                out.append(sel+'{'+body+'}')
            elif keep:
                comments=''.join(re.findall(r'/\*.*?\*/',st,flags=re.S))
                out.append(lead+(comments+'\n' if comments else '')+','.join(k.strip() for k in keep)+' {'+body+'}')
            else:
                comments=''.join(re.findall(r'/\*.*?\*/',st,flags=re.S))
                out.append(lead+comments)
        i=k+1
    return ''.join(out)

s=process(s)
s=re.sub(r'\n{3,}', '\n\n', s)
s=s.replace('.dream-input::placeholder { color: rgba(13, 13, 13, 0.3); text-shadow: none; }\n','')
s=s.replace('.dream-input:focus-visible { outline: 3px solid var(--ink); outline-offset: 3px; }','.dream-input:focus, .dream-input:focus-visible { outline: none; border-bottom-color: var(--magenta); }')
s+='''
/* simplified home */
.dream-input { display: block; resize: none; overflow: hidden; line-height: 1.12; white-space: pre-wrap; overflow-wrap: anywhere; caret-color: var(--magenta); border-radius: 0; transition: border-color 0.15s ease; }
.home-grid, .home-right { gap: 32px; }
.dream-block { display: flex; flex-direction: column; gap: 16px; }
@media (min-width: 1200px) {
  .home-grid { grid-template-columns: 1fr 1fr; gap: 72px; }
  .home-left { justify-content: center; }
  .home-right { gap: 30px; justify-content: center; }
  .tagline { font-size: 26px !important; max-width: 26ch; }
  .dream-input { font-size: min(1em, calc((50vw - 140px) / 10)); }
  .dream-word { font-size: min(64px, calc((50vw - 140px) / 8.8)); }
}
'''
open(p,'w').write(s)
print('ok', len(s))

p='/app/backend/server.py'
s=open(p).read()
s=s.replace('''CHECK_PROMPT = """You review a comic argument between a CHARACTER and the USER. For each round answer strictly:''','''CHECK_PROMPT = """You review a comic argument between a CHARACTER and the USER (who shared a dream).
Character voices: Papa = paisa and stability; Mummy = worries and compares; Chacha = brags about his kid abroad; Dost = roasts with nicknames; Sharma Ji = his son; Kaam Waali Didi = cheeky, street-smart; Rishtedaar = shaadi kab; Ex = passive-aggressive; Boss = meetings, deadlines, appraisals; Dadi = sweet but savage; Teacher = toppers; Insta Commenter = 'bro thinks'.
Be strict. For each round answer:''')
open(p,'w').write(s)
