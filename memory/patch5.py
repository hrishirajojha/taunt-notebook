p='/app/backend/server.py'
s=open(p).read()
s=s.replace('''        data["rounds"] = fixed
    return data''','''        merged = []
        for r in fixed:
            if merged and isinstance(r, dict) and isinstance(merged[-1], dict) and not set(r) & set(merged[-1]) and len(merged[-1]) < 3:
                merged[-1].update(r)
            else:
                merged.append(r)
        data["rounds"] = merged
    return data''')
open(p,'w').write(s)
p='/app/frontend/src/App.css'
s=open(p).read()
s=s.replace('  .ko-actions { margin-top: 10px; }','  .ko-actions { margin-top: 10px; }\n  .ko-mode .ko-user { font-size: 20px; top: calc(100% + 2px); }')
open(p,'w').write(s)
print('ok')
