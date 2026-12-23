"""Generate comparison figures from verified fixed designs."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
with (root/'data/common_service.csv').open() as f:
    rows = [r for r in csv.DictReader(f) if r['status']=='accepted' and
            [float(r[k]) for k in ('elec_USD_kWh','water_USD_m3','lifetime_yr','IEC_cost_factor')]==[.12,1.5,15,1]]
names = list(dict.fromkeys(r['climate'] for r in rows))
fig, axes = plt.subplots(1,2,figsize=(8,3.2),layout='constrained')
for ax,metric,title in zip(axes,('UCC_iec_USD_kWh','breakeven_elec_USD_kWh'),
                           ('Cost per kWh of cooling (USD)','Break-even electricity (USD/kWh)')):
    for fan,offset,color in [('split',-.1,'#06676C'),('common',.1,'#BE511E')]:
        vals = [float(next(r for r in rows if r['climate']==n and r['fan']==fan)[metric]) for n in names]
        ax.scatter(vals,[i+offset for i in range(len(names))],label=fan,color=color)
    ax.set_yticks(range(len(names)),names if ax==axes[0] else [])
    ax.set_ylim(len(names)-.5,-.5)
    ax.set_xlim(left=0)
    ax.set_title(title,fontsize=10)
    ax.grid(axis='x',alpha=.25)
    ax.spines[['right','top']].set_visible(False)
axes[0].axvline(float(rows[0]['UCC_vc_USD_kWh']),color='#454565',ls='--',label='VC')
axes[1].axvline(.12,color='#454565',ls='--',label='assumed tariff')
for ax in axes:
    ax.legend(loc='upper center',bbox_to_anchor=(.5,-.12),ncol=3,frameon=False,fontsize=8)
for ext in ('pdf','png'):
    fig.savefig(root/f'figures/service.{ext}',dpi=300)

import json
with (root/'data/design_replay.csv').open() as f:
    replay = list(csv.DictReader(f))
kkt = [r for r in replay if r['id']=='KKT']
front = [r for r in replay if r['id']!='KKT']
liu = json.loads((root/'data/replay_inputs/phase3_benchmark_validation.json').read_text())['benchmarks'][-1]['table2_falling_film']['points']
def plot(name, xlabel, ylabel, draw):
    fig, ax = plt.subplots(figsize=(4.4,2.55),layout='constrained')
    ax.spines[['top','right']].set_visible(False)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_axisbelow(True)
    ax.grid(axis='y',alpha=.25)
    draw(ax)
    for ext in ('pdf','png'):
        fig.savefig(root/f'figures/{name}.{ext}',dpi=300)
    plt.close(fig)

teal, rust = '#06676C','#BE511E'
def capacity(ax):
    ax.barh([r['climate'] for r in kkt],[100*(1-float(r['Q_W'])/float(r['load_W'])) for r in kkt],
            color=[rust if 'cells' in r['excluded_by'] else teal for r in kkt])
    ax.invert_yaxis()

def errors(ax):
    ax.bar([r['test_no'] for r in liu],[r['T_sup_err_C'] for r in liu],color=teal)
    ax.set_xticks(range(1,18,2))

def residuals(ax):
    ax.axhline(1e-8,color=rust,ls='--')
    ax.scatter([int(r['id']) for r in front],[float(r['max_local']) for r in front],color=teal)
    ax.set_yscale('log')
    ax.set_xticks(range(1,18,2))

def archive(ax):
    for rejected,color in [(False,teal),(True,rust)]:
        pts=[r for r in front if bool(r['excluded_by'])==rejected]
        ax.scatter([float(r['eps_dp']) for r in pts],[float(r['N_s'])*1000 for r in pts],
                   color=color,label='rejected' if rejected else 'retained')
    ax.legend(frameon=False,fontsize=8)

def closure(ax):
    for key,label,color in [('entropy_raw','raw',rust),('entropy_adj','adjusted',teal)]:
        ax.scatter([int(r['id']) for r in front],[float(r[key]) for r in front],color=color,label=label)
    ax.set_yscale('log')
    ax.set_xticks(range(1,18,2))
    ax.legend(frameon=False,fontsize=8)

plot('capacity','Capacity shortfall (%)','',capacity)
plot('liu_errors','Steady test number','Prediction minus data (K)',errors)
plot('residuals','Candidate number','Maximum cell residual',residuals)
plot('archive_front','Dew-point effectiveness',r'$10^3 N_s$',archive)
plot('closure','Candidate number','Relative entropy residual',closure)

def batch_quality(ax):
    records = json.loads((root/'data/sobol_recovery.json').read_text())['records']
    ax.axhline(1, color='#484848', lw=1, ls='--')
    ax.text(.98,.95,'Acceptance limit',ha='right',va='top',fontsize=8,transform=ax.transAxes)
    start = 0
    ticks = []
    for seed in (42,137,2026):
        group = [r for r in records if r['seed']==seed]
        xs = range(start,start+len(group))
        ticks.append(start+(len(group)-1)/2)
        ax.scatter(xs,[max(r['cells'].values())/1e-8 for r in group],s=7,
                   c=rust,label='Local balances' if not start else None)
        ax.scatter(xs,[max(r['entropy'],r['exergy'])/1e-11 for r in group],
                   s=7,c=teal,marker='x',label='Adjusted balances' if not start else None)
        start += len(group)
        if start<len(records):
            ax.axvline(start-.5, color='#cccccc', lw=.7)
    ax.set_xticks(ticks,['42','137','2026'])
    ax.set_yscale('log')
    ax.set_ylim(top=4)
    ax.legend(ncol=2,frameon=False,fontsize=8,loc='lower center',bbox_to_anchor=(.5,1))
plot('batch_quality','Sobol scramble seed','Residual / limit',batch_quality)
