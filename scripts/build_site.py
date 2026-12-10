import datetime, json, os, shutil, subprocess, sys
from pathlib import Path
from run_experiment import ROOT,DATA,run,sha

def main():
    cached=run(DATA,Path(os.environ.get('EXPERIMENT_CACHE_DIR',str(ROOT/'.work/cache')))); public=ROOT/'docs/generated'; public.mkdir(parents=True,exist_ok=True)
    for f in cached.iterdir():
        if f.name=='results.md': shutil.copy2(f,ROOT/'docs/results.md')
        else: shutil.copy2(f,public/f.name)
    commit=os.environ.get('GITHUB_SHA') or subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    dirty=subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],text=True).strip()
    date=datetime.datetime.now(datetime.timezone.utc).isoformat(); data=sha(DATA)
    version={'commit':commit,'built_at':date,'data_sha256':data,'cache_key':cached.name,'dirty':bool(dirty)}
    (public/'version.json').write_text(json.dumps(version,indent=2),encoding='utf-8')
    (ROOT/'docs/version.md').write_text(f'# Версия сборки\n\n- Commit: `{commit}`\n- Дата UTC: `{date}`\n- SHA-256 данных: `{data}`\n- Ключ расчёта: `{cached.name}`\n- Локальные изменения tracked: {bool(dirty)}\n\n[Машиночитаемая версия](generated/version.json)\n',encoding='utf-8')
    # Formula is native MathML, generated pre-build, no JS or external requests.
    from latex2mathml.converter import convert
    template=(ROOT/'templates/methodology.md').read_text(encoding='utf-8')
    for token,tex in {'BRIER':r'\frac{1}{n}\sum_{i=1}^{n}(p_i-y_i)^2','BETA':r'\sigma(a\ln p-b\ln(1-p)+c)'}.items(): template=template.replace('%%'+token+'%%',convert(tex,display='block'))
    (ROOT/'docs/methodology.md').write_text(template,encoding='utf-8')
    if os.environ.get('NEGATIVE_TEST')=='1':
        with (ROOT/'docs/methodology.md').open('a',encoding='utf-8') as f: f.write('\n[Контролируемая битая ссылка](nonexistent.md)\n')
    subprocess.run([sys.executable,'-m','mkdocs','build','--strict','--site-dir',os.environ.get('SITE_DIR','site')],check=True,cwd=ROOT)

if __name__=='__main__': main()
