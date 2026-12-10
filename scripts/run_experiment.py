"""Content-addressed RF + monotone beta calibration; no input writes."""
import argparse, hashlib, importlib.metadata as md, json, os, platform, shutil, sys, tempfile, time
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.calibration import calibration_curve
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score, average_precision_score, accuracy_score, f1_score
from sklearn.pipeline import make_pipeline

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/raw/doh_flows.csv'; CONFIG=ROOT/'experiment.json'
FILES=('metrics.csv','audit.json','calibration.png','scores.png','results.md')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def identity(data=DATA):
    versions={d.metadata['Name']:d.version for d in md.distributions()}
    return {'data_sha256':sha(data),'code_sha256':sha(Path(__file__)), 'parameters_sha256':sha(CONFIG), 'requirements_sha256':sha(ROOT/'requirements.txt'),'python':platform.python_version(),'platform':platform.platform(),'machine':platform.machine(),'packages':versions}
def key_for(identity): return hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
def valid(folder,key):
    try:
        m=json.loads((folder/'manifest.json').read_text()); return m['key']==key and set(m['files'])==set(FILES) and all(sha(folder/f)==h for f,h in m['files'].items())
    except (OSError,ValueError,KeyError,TypeError): return False

def beta_fit(p,y,eps):
    p=np.clip(p,eps,1-eps); x=np.column_stack([np.log(p),-np.log1p(-p),np.ones(len(p))]); y=np.asarray(y)
    def loss(w):
        z=x@w; return np.mean(np.logaddexp(0,z)-y*z), x.T@(expit(z)-y)/len(y)
    result=minimize(loss,[1.,1.,0.],jac=True,method='L-BFGS-B',bounds=[(0,None),(0,None),(None,None)])
    if not result.success: raise RuntimeError(result.message)
    return result.x

def beta_predict(p,w,eps):
    p=np.clip(p,eps,1-eps); return expit(w[0]*np.log(p)-w[1]*np.log1p(-p)+w[2])

def split(df):
    # Group-level deterministic split: largest host by class trains; second calibrates;
    # third tests; extra hosts assigned to currently most underfilled target fraction.
    assignment={}; targets=np.array([.6,.2,.2]); names=['train','calibration','test']
    for label, rows in df.groupby('Label'):
        counts=rows.groupby('Group').size().sort_index().sort_values(ascending=False,kind='stable')
        if len(counts)<3: raise ValueError(f'Need >=3 distinct hosts for {label}')
        totals=np.zeros(3)
        for i,(group,n) in enumerate(counts.items()):
            j=i if i<3 else int(np.argmin(totals/(targets*len(rows))))
            if group in assignment: raise ValueError('Group has mixed labels: redesign split')
            assignment[group]=names[j]; totals[j]+=n
    return df.Group.map(assignment)

def calculate(data, out, meta):
    cfg=json.loads(CONFIG.read_text()); features=cfg['features']; df=pd.read_csv(data)
    if set(df.Label)!= {'Benign','Malicious'}: raise ValueError('Unexpected label set')
    if df.Group.isna().any(): raise ValueError('Missing group')
    x=df[features].apply(pd.to_numeric,errors='raise').replace([np.inf,-np.inf],np.nan)
    df[features]=x; dupe=df.duplicated(features,keep=False); original=len(df)
    # Remove all repeated feature vectors even across hosts/classes before splitting.
    df=df.loc[~dupe].copy(); df['split']=split(df)
    parts={name:df.loc[df.split==name] for name in ['train','calibration','test']}
    for a,b in [('train','calibration'),('train','test'),('calibration','test')]:
        assert set(parts[a].Group).isdisjoint(parts[b].Group)
    audit={'input_rows':original,'removed_duplicate_rows':int(dupe.sum()),'features':features,'missing_values':int(x.isna().sum().sum()),'split':{k:{'rows':len(v),'groups':v.Group.nunique(),'classes':v.Label.value_counts().to_dict()} for k,v in parts.items()}}
    y=lambda d:(d.Label=='Malicious').astype(int)
    train,cal,test=(parts[k] for k in ['train','calibration','test'])
    model=make_pipeline(SimpleImputer(strategy='median'),RandomForestClassifier(n_estimators=cfg['n_estimators'],min_samples_leaf=cfg['min_samples_leaf'],random_state=cfg['seed'],n_jobs=1))
    model.fit(train[features],y(train)); pcal=model.predict_proba(cal[features])[:,1]; p=model.predict_proba(test[features])[:,1]; t=y(test)
    w=beta_fit(pcal,y(cal),cfg['epsilon']); q=beta_predict(p,w,cfg['epsilon']); audit['beta_coefficients']=w.tolist()
    rows=[]
    for name,pred in [('RF',p),('RF + Beta',q)]:
        rows.append({'model':name,'Brier':brier_score_loss(t,pred),'Log loss':log_loss(t,pred),'ROC-AUC':roc_auc_score(t,pred),'AP':average_precision_score(t,pred),'Accuracy':accuracy_score(t,pred>=.5),'F1':f1_score(t,pred>=.5)})
    metrics=pd.DataFrame(rows); metrics.to_csv(out/'metrics.csv',index=False); (out/'audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding='utf-8')
    fig,ax=plt.subplots(figsize=(6,5)); ax.plot([0,1],[0,1],'--',color='gray',label='Ideal')
    for name,pred in [('RF',p),('RF + Beta',q)]:
        obs,mean=calibration_curve(t,pred,n_bins=10,strategy='uniform'); ax.plot(mean,obs,'o-',label=name)
    ax.set(xlabel='Mean predicted probability',ylabel='Observed malicious fraction',title='Held-out host reliability'); ax.legend(); fig.tight_layout(); fig.savefig(out/'calibration.png',dpi=150); plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4)); metrics.set_index('model')[['Brier','Log loss']].plot.bar(ax=ax,rot=0); ax.set(ylabel='Loss (lower is better)',title='Calibration on held-out hosts'); fig.tight_layout(); fig.savefig(out/'scores.png',dpi=150); plt.close(fig)
    lines=['# Результаты эксперимента','',f'Входных строк: {original}; удалено повторяющихся по признакам строк: {dupe.sum()}; осталось {len(df)}. Пропущенных значений в выбранных признаках: {audit["missing_values"]}.','', '| Набор | Строк | Узлов | Benign | Malicious |','|---|---:|---:|---:|---:|']
    for k,v in audit['split'].items(): lines.append(f'| {k} | {v["rows"]} | {v["groups"]} | {v["classes"].get("Benign",0)} | {v["classes"].get("Malicious",0)} |')
    lines+=['','| Модель | Brier ↓ | Log loss ↓ | ROC-AUC ↑ | AP ↑ | Accuracy ↑ | F1 ↑ |','|---|---:|---:|---:|---:|---:|---:|']
    for r in rows: lines.append('| '+r['model']+' | '+' | '.join(f'{r[k]:.6f}' for k in list(r)[1:])+' |')
    lines+=['',f'Изменение Brier (Beta − RF): {rows[1]["Brier"]-rows[0]["Brier"]:+.6f}; Log loss: {rows[1]["Log loss"]-rows[0]["Log loss"]:+.6f}. Отрицательная разность означает улучшение.','', '![Надёжность вероятностей](generated/calibration.png)','','![Функции потерь](generated/scores.png)','','[CSV метрик](generated/metrics.csv) · [Аудит](generated/audit.json) · [Манифест](generated/manifest.json)','','Результат относится только к этой подвыборке и выбранным узлам; не является оценкой готовой системы белых списков.']
    (out/'results.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

def run(data,cache,force=False):
    start=time.perf_counter(); ident=identity(data); key=key_for(ident); folder=cache/key; cache.mkdir(parents=True,exist_ok=True)
    hit=not force and valid(folder,key)
    if not hit:
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            out=Path(tmp); calculate(data,out,ident); (out/'manifest.json').write_text(json.dumps({'key':key,'identity':ident,'files':{f:sha(out/f) for f in FILES}},indent=2),encoding='utf-8')
            if folder.exists(): shutil.rmtree(folder)
            shutil.copytree(out,folder)
    elapsed=time.perf_counter()-start
    print(json.dumps({'cache':'HIT' if hit else 'MISS','key':key,'seconds':elapsed}),flush=True)
    return folder

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--data',type=Path,default=DATA); p.add_argument('--cache',type=Path,default=ROOT/'.work/cache'); p.add_argument('--force',action='store_true'); a=p.parse_args(); run(a.data,a.cache,a.force)
