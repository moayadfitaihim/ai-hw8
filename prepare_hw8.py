#!/usr/bin/env python3
"""Run AI100 HW8 from the instructor's lab folders; optionally use public reference.
Requires jupyter/nbclient and dependencies. No GitHub credentials required.
"""
import argparse, copy, io, json, re, shutil, tempfile, urllib.request, zipfile
from pathlib import Path
import nbformat as nbf
from nbclient import NotebookClient

REF = 'https://github.com/Shaurya-cloud-crypto/ai100-hw8'
LABS = ('student_score_lab', 'fraud_tree_lab')
ANS = dict(zip([f'P{i}' for i in range(1,10)], ['B','B',0,'B','A','A','B','B','B']))
ANS.update({'O1':'B','O2':50/3,'O3':'B','O4':'A','O5':'B','O6':'A', 'L1':'B','L2':0.223,'L3':'C','L4':'A','L5':'B','L6':'A', 'Q1':0.42,'Q3':'B','Q4':0.75,'Q5':0.60})
NAMES = ['01_fix_the_pipeline.ipynb','02_linear_regression.ipynb','03_logistic_regression.ipynb']

def read(path): return nbf.read(path, as_version=4)
def write(nb,path): nbf.write(nb,path)
def execute(nb, path):
    print('  Executing:', path.name, flush=True)
    NotebookClient(nb,timeout=300,kernel_name='python3', resources={'metadata':{'path':str(path.parent)}}).execute()
    return nb

def clear(nb):
    # Remove prior student discussion cells, but retain instructor questions.
    nb.cells = [c for c in nb.cells if not (c.cell_type=='markdown' and re.match(r'^\s*#+\s*(?:my answers|hw8 answers|discussion answers|your turn answers|answers to)',c.source,re.I))]
    for c in nb.cells:
        if c.cell_type=='code':
            c.outputs=[]; c.execution_count=None
        c.metadata.pop('execution',None)
    return nb

def checks(nb, is_fraud=False):
    found=set()
    for c in nb.cells:
        if c.cell_type!='code': continue
        for key in re.findall(r'\bcheck\(\s*[\'\"]([POLQ]\d+)[\'\"]\s*,',c.source):
            found.add(key)
            if key not in ANS:
                # Q2 question is absent from the example. Use the original question.
                idx=nb.cells.index(c)
                for prior in nb.cells[max(0,idx-3):idx+1]:
                    print(prior.source[:1800])
                raw=input(f'Enter your answer to {key}: ').strip()
                try: ANS[key]=float(raw)
                except ValueError: ANS[key]=raw
            c.source=re.sub(r'(\bcheck\(\s*[\'\"]'+key+r'[\'\"]\s*,\s*)(?:[\'\"][^\'\"]*[\'\"]|[-+]?\d+(?:\.\d+)?)(\s*\))', lambda m:m[1]+repr(ANS[key])+m[2], c.source)
    if is_fraud and len(found)<5:
        print('WARNING: only',len(found),'fraud checkpoints found; obtain the original instructor notebook for full credit.')
    return found

def patches(nb):
    boxes={}; targets={}; fixes={}
    for i,c in enumerate(nb.cells):
        if c.cell_type=='markdown':
            m=re.search(r'^#{2,4}\s+Patch\s+(\d+)\s*[-–:]',c.source,re.M|re.I)
            if m:
                k=int(m[1]); match=re.search(r'```python\s*\n(.*?)\n```',c.source,re.S)
                if not match: raise ValueError(f'Patch {k} code box not found')
                boxes[k]=i; fixes[k]=match[1]
        elif c.cell_type=='code':
            m=re.match(r'\s*#\s*PATCH\s+(\d+)\b',c.source,re.I)
            if m: targets[int(m[1])]=i
    if set(boxes)!=set(range(1,10)) or set(targets)!=set(range(1,10)):
        raise ValueError(f'Expected 9 patch boxes and 9 code cells; found {boxes.keys()}, {targets.keys()}')
    return boxes,targets,fixes

def guess_line(source,guess):
    lines=source.splitlines()
    for j,line in enumerate(lines):
        if 'write your guess here' in line.lower():
            # The example puts the existing guess at the end; replace, don't reuse it.
            m=re.search(r'(write your guess here[^\n]*?:)',line,re.I)
            if m: lines[j]=line[:m.end()]+' **'+guess+'**';return '\n'.join(lines)
        if 'predict before you paste' in line.lower() and re.search(r'_{3,}',line):
            lines[j]=re.sub(r'_{3,}',guess,line);return '\n'.join(lines)
    return source+'\n\n**My prediction:** '+guess

def add_md(nb,text): nb.cells.append(nbf.v4.new_markdown_cell(text))
def evidence(nb,path,code):
    nb.cells.append(nbf.v4.new_markdown_cell('## Additional discussion experiments\nThe following cell calculates evidence for the discussion answers.'))
    nb.cells.append(nbf.v4.new_code_cell(code))
    execute(nb,path)
    for o in nb.cells[-1].outputs:
        if o.output_type=='stream':
            for line in o.text.splitlines():
                if line.startswith('HW8_JSON='): return json.loads(line[len('HW8_JSON='):])
    raise RuntimeError('Discussion evidence did not produce metrics')

LINEAR = r'''import json
# Calculate the learning-rate convergence and the stable-step boundary.
minimum=mse(b0_best,b1_best)
_, slow=gradient_descent(0.005,steps=30000)
idx=np.flatnonzero(slow<=minimum+1)
H=2*np.c_[np.ones(len(x)),x].T @ np.c_[np.ones(len(x)),x]/len(x)
limit=2/np.linalg.eigvalsh(H).max()
trial=float(np.floor(limit*10000)/10000)
_, trial_losses=gradient_descent(trial,steps=30000)
small=[f for f in FEATURES if f not in ('section_B','section_C')]
reduced=LinearRegression().fit(X_train[small],y_train)
perfect=pd.DataFrame([{f:(10 if f=='hw_avg' else 0 if f.startswith('section_') else 1) for f in FEATURES}])
student=new_students.loc[[2],FEATURES].copy()
base=float(lin.predict(student)[0]); candidates={}
for f in ['hw_avg','on_time_rate','midterm_attendance','final_attendance','exercises']:
    if f not in FEATURES: continue
    coefficient=float(lin.coef_[FEATURES.index(f)])
    if coefficient<=0: continue
    change=max(0,(70-base)/coefficient)
    if f=='exercises': change=1-float(student[f].iloc[0])
    top=10 if f=='hw_avg' else 1
    if float(student[f].iloc[0])+change<=top+1e-9:
        alt=student.copy();alt[f]+=change
        if lin.predict(alt)[0]>=70-1e-8:
            candidates[f]={'new_value':float(alt[f].iloc[0]),'change':float(change),'prediction':float(lin.predict(alt)[0]),'fraction_of_range':float(change/top)}
print('HW8_JSON='+json.dumps({'steps':int(idx[0]) if len(idx) else None,'minimum':float(minimum),'limit':float(limit),'trial':trial,'trial_loss':float(trial_losses[-1]),'perfect':float(lin.predict(perfect[FEATURES])[0]),'full_r2':float(r2_score(y_test,lin.predict(X_test))),'reduced_r2':float(r2_score(y_test,reduced.predict(X_test[small]))),'student3':base,'changes':candidates}))'''
LOGISTIC = r'''import json
thresholds=pd.DataFrame(rows)
long_runs={str(lr):float(gd_logistic(X_raw,y_tr,lr,steps=3000)[-1]) for lr in [0.01,0.03,0.1,0.3,1.0,3.0]}
student=new_students.loc[[1],FEATURES].copy()
def probability(row):
    transformed=row if scaler is None else pd.DataFrame(scaler.transform(row),columns=FEATURES)
    return float(logit.predict_proba(transformed)[0,1])
changes={}
for name, fields in [('on-time homework',['on_time_rate']),('attendance',['midterm_attendance','final_attendance']),('exercise',['exercises'])]:
    altered=student.copy()
    for field in fields: altered[field]=1
    changes[name]=probability(altered)
print('HW8_JSON='+json.dumps({'thresholds':thresholds.to_dict('records'),'pass_rate':float(y_test.mean()),'fails':int((y_test==0).sum()),'caught':int(((y_pred==0)&(y_test==0)).sum()),'long_runs':long_runs,'optimum':float(optimum),'base':probability(student),'changes':changes}))'''
FRAUD = r'''import json
from sklearn.metrics import confusion_matrix
out={}
for crit in ['gini','entropy']:
    model=DecisionTreeClassifier(criterion=crit,max_depth=MAX_DEPTH,min_samples_leaf=20,random_state=42).fit(X_train,y_train)
    pred=model.predict(X_test)
    out[crit]={'matrix':confusion_matrix(y_test,pred).tolist(),'precision':float(precision_score(y_test,pred,zero_division=0)),'recall':float(recall_score(y_test,pred,zero_division=0)),'root':f'{X.columns[model.tree_.feature[0]]} <= {model.tree_.threshold[0]:.2f}'}
print('HW8_JSON='+json.dumps(out))'''

def run_experiment(original,path,kind):
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)/'student_score_lab'; shutil.copytree(path.parent.parent,root,ignore=shutil.ignore_patterns('outputs','data','__pycache__'))
        (root/'data').mkdir(); (root/'outputs').mkdir()
        nb=copy.deepcopy(original); _,targets,_=patches(nb)
        if kind=='leak':
            nb.cells[targets[7]].source='# PATCH 7 intentionally disabled for leakage experiment\ndf["letter_grade_numeric"] = df["letter_grade"].map({"F":0,"D":1,"C":2,"B":3,"A":4})\nFEATURES.append("letter_grade_numeric")'
        else:
            changed=False
            for c in nb.cells:
                if c.cell_type=='code' and re.search(r'\["final_score"\]\s*>=\s*70',c.source):
                    c.source=re.sub(r'(\["final_score"\]\s*>=\s*)70',r'\g<1>60',c.source);changed=True
            if not changed: raise ValueError('Pass-mark expression not found')
        execute(nb, root/'notebooks'/path.name)
        import pandas as pd
        row=pd.read_csv(root/'outputs'/'scoreboard.csv').iloc[-1].to_dict()
        test=pd.read_csv(root/'data'/'test_processed.csv')
        row['pass_rate']=float(test.passed.mean()); return row

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=Path.cwd(),help='folder containing both ORIGINAL lab folders')
    p.add_argument('--out',type=Path,default=Path.cwd()/'HW8_ready')
    p.add_argument('--example',action='store_true',help='Use public example for instructor code only, not previous answers or outputs; missing Q2 warning applies.')
    args=p.parse_args(); dest=args.out.resolve()
    if dest.exists(): raise SystemExit(f'{dest} already exists. Choose a new --out directory.')
    with tempfile.TemporaryDirectory() as temp:
        if args.example:
            print('Using public reference; instructor notebook versions may differ. Prior output and student answers will be discarded.')
            request=urllib.request.Request(REF.replace('github.com','codeload.github.com')+'/zip/refs/heads/main',headers={'User-Agent':'AI100-HW8-lab-runner'})
            with urllib.request.urlopen(request,timeout=90) as r: archive=zipfile.ZipFile(io.BytesIO(r.read()))
            archive.extractall(temp); source=Path(temp)/'ai100-hw8-main'
        else: source=args.source.resolve()
        for lab in LABS:
            if not (source/lab/'notebooks').is_dir(): raise SystemExit(f'Missing {source/lab}/notebooks. Extract official ZIPs first or explicitly use --example.')
        dest.mkdir()
        for lab in LABS:
            shutil.copytree(source/lab,dest/lab,ignore=shutil.ignore_patterns('__pycache__','.ipynb_checkpoints'))
    student=dest/LABS[0]; fraud=dest/LABS[1]
    for folder in [student/'data',student/'outputs']:
        if folder.exists(): shutil.rmtree(folder)
        folder.mkdir()
    # The fraud data generator recreates the synthetic transactions; don't use the other student's data copy.
    (fraud/'data'/'transactions.csv').unlink(missing_ok=True)
    paths=[student/'notebooks'/n for n in NAMES]
    if not paths[2].exists():
        matches=list((student/'notebooks').glob('03*.ipynb'))
        if len(matches)==1: paths[2]=matches[0]
    nb=clear(read(paths[0])); boxes,targets,fixes=patches(nb); checks(nb)
    for k in targets: nb.cells[targets[k]].source=f'# PATCH {k} - not applied yet'
    execute(nb,paths[0]); write(nb,paths[0]); guesses={}
    for k in range(1,10):
        print('\n'+nb.cells[boxes[k]].source.split('```')[0].split('**Predict')[0])
        while True:
            guess=input(f'Your prediction for Patch {k} (up/down/same): ').strip().lower()
            if guess in ('up','down','same'): break
        guesses[k]=guess; nb.cells[boxes[k]].source=guess_line(nb.cells[boxes[k]].source,guess)
        nb.cells[targets[k]].source=f'# PATCH {k}\n'+fixes[k]
        execute(nb,paths[0]); write(nb,paths[0])
    import pandas as pd
    board=pd.read_csv(student/'outputs'/'scoreboard.csv'); print(board.to_string(index=False))
    if len(board)!=10: raise RuntimeError(f'Expected baseline + 9 runs, found {len(board)}. Check scoreboard reset setting.')
    diffs=board.R2.diff(); biggest=int(diffs.idxmax()); actual={i:'same' if abs(diffs.iloc[i])<1e-8 else ('up' if diffs.iloc[i]>0 else 'down') for i in range(1,10)}
    wrong=[f'Patch {i}: predicted {guesses[i]}, observed {actual[i]}' for i in range(1,10) if guesses[i]!=actual[i]]
    leak=run_experiment(nb,paths[0],'leak'); sixty=run_experiment(nb,paths[0],'sixty')
    add_md(nb, f'''## Your turn — discussion draft (review before submission)
1. Patch {biggest} had the largest observed R² improvement, from {board.R2.iloc[biggest-1]:.4f} to {board.R2.iloc[biggest]:.4f}. Prediction mismatches: {('; '.join(wrong) if wrong else 'none using the exact direction of the change')}. Explain one mismatch in your own words by comparing its symptom with the result. The baseline was {board.R2.iloc[0]:.4f}; the final R² was {board.R2.iloc[-1]:.4f}.
2. The separate experiment disabling Patch 7 and including numerical letter grade produced R² = {leak['R2']:.4f}. Letter grade is derived from the target, so this leaks information unavailable before the final grade. The inflated score is not evidence of a useful real-world predictor.
3. Treating an impossible 120% as missing avoids inventing a value; capping at 100% preserves the possibility that a near-perfect attendance record was mistyped. I would use missing unless there is a documented reason to cap the values.''')
    write(nb,paths[0])
    nb2=clear(read(paths[1])); checks(nb2); d=evidence(nb2,paths[1],LINEAR)
    changes='; '.join(f"{k}: +{v['change']:.4f} to {v['new_value']:.4f} (prediction {v['prediction']:.2f})" for k,v in d['changes'].items())
    smallest=min(d['changes'],key=lambda k:d['changes'][k]['fraction_of_range']) if d['changes'] else 'none of these individually'
    add_md(nb2,f'''## Your turn — discussion draft (review before submission)
1. At learning rate 0.005, the algorithm reaches within one MSE point of the minimum after {d['steps']} steps (search limit 30,000). The estimated stable learning-rate boundary is {d['limit']:.5f}; the trial rate {d['trial']:.4f} ends with MSE {d['trial_loss']:.3f}, compared with minimum {d['minimum']:.3f}. Larger rates can overshoot and diverge.
2. The perfect student prediction is {d['perfect']:.2f}. Ordinary least squares fits an unrestricted linear function, so outputs can exceed 100. Clipping predictions to 0–100 is a practical display rule; a bounded model is another option.
3. All-feature test R² is {d['full_r2']:.4f}, versus {d['reduced_r2']:.4f} without the section columns. Compare the difference: if it is small, those columns offer little predictive value on this test set; if R² rises, they may have added noise.
4. Final attendance is not fully known at midterm. It would use future information, so an early-warning model should exclude it or use only attendance observed by then.
5. Student 3 starts at {d['student3']:.2f}. Feasible single-feature changes to reach 70: {changes or 'none of the tested continuous or binary features'}. Measuring change as a fraction of each feature's available scale, the smallest is {smallest}. This definition makes unlike units more comparable.''')
    write(nb2,paths[1]); nb3=clear(read(paths[2])); checks(nb3); d=evidence(nb3,paths[2],LOGISTIC)
    choice=min(d['thresholds'],key=lambda r:(r['fails missed'],r['passers emailed anyway']))
    best=max(d['changes'],key=d['changes'].get)
    add_md(nb3,f'''## Your turn — discussion draft (review before submission)
1. I would use threshold {choice['threshold']}: it catches {choice['fails caught']} failing students and misses {choice['fails missed']}, while emailing {choice['passers emailed anyway']} students who would pass. Missing a struggling student costs more than sending an extra email, so I prioritize catching failures over raw accuracy.
2. At 3,000 steps the best unscaled log-loss is {min(d['long_runs'].values()):.4f}, versus optimum {d['optimum']:.4f}. The additional iterations cost ten times as much work as 300 steps and scaling can make convergence much faster.
3. Changing the pass mark from 70 to 60 in a separate full pipeline run changes the test pass rate (the always-pass baseline accuracy) from {d['pass_rate']:.1%} to {sixty['pass_rate']:.1%}. Fails found changes from {d['caught']} of {d['fails']} to {sixty['fails_found']}. The lower cutoff reclassifies scores from 60 to 69 as passes, so class balance and the number of failures change; the classifier is retrained on the new labels.
5. Student 2's original probability is {d['base']:.3f}. Setting the on-time rate to 100% gives {d['changes']['on-time homework']:.3f}; setting both attendance rates to 100% gives {d['changes']['attendance']:.3f}; exercising gives {d['changes']['exercise']:.3f}. Under these specified interventions, {best} gives the highest probability. This is a model prediction, not proof that the intervention causes a higher score.''')
    write(nb3,paths[2]); fp=fraud/'notebooks'/'fraud_tree_gini_vs_entropy.ipynb'; fn=clear(read(fp)); checks(fn,True)
    def criterion(value):
        for c in fn.cells:
            if c.cell_type=='code' and re.search(r'^CRITERION\s*=',c.source,re.M):
                c.source=re.sub(r'(^CRITERION\s*=\s*)[\'\"]\w+[\'\"]',lambda m:m[1]+repr(value),c.source,flags=re.M);return
        raise ValueError('CRITERION setting missing')
    criterion('entropy');execute(fn,fp);criterion('gini');d=evidence(fn,fp,FRAUD)
    lines=['## HW8 answers — discussion draft (review before submission)','Both models use the same time split, depth and random seed.']
    for name in ['entropy','gini']:
        r=d[name]; (tn,fpv),(fnv,tp)=r['matrix'];lines.append(f'**{name.title()}**: TN = {tn:,}, FP = {fpv:,}, FN = {fnv:,}, TP = {tp:,}. Precision = {r["precision"]:.3f}; recall = {r["recall"]:.3f}. First split: `{r["root"]}`.')
    hi=max(d,key=lambda k:d[k]['recall']);hp=max(d,key=lambda k:d[k]['precision'])
    lines.append(f'At this depth, {hi} has the higher (or tied) recall and {hp} the higher (or tied) precision. The best choice depends on the costs of missed fraud versus falsely blocking legitimate transactions. Accuracy can be misleading when fraud is rare because a model can predict nearly everything as legitimate. The saved main run is Gini, as required.')
    add_md(fn,'\n\n'.join(lines));write(fn,fp)
    (dest/'README.md').write_text('# AI100 HW8\n\nStudent score and fraud decision-tree labs.\n\n'+('Source: instructor lab code in the public [reference repository]('+REF+'). Prior saved student outputs were removed and models were independently rerun. This reference lacks one fraud checkpoint; consult the original instructor ZIP.\n' if args.example else 'Source: instructor-provided lab folders.\n')+'\nDiscussion drafts and checkpoint suggestions were prepared with AI assistance; review against the course rubric.\n')
    print('\nFINISHED:',dest,'\nReview Markdown drafts, every checkpoint result and fraud Q2 before uploading both folders. No GitHub upload was performed.')
if __name__=='__main__': main()