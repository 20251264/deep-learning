from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from rdkit import Chem, DataStructs, rdBase
from rdkit.Chem import rdFingerprintGenerator
rdBase.DisableLog('rdApp.*')
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'experiment/03_screening_library'
INP=BASE/'input'; OUT=BASE/'output'
TRAIN=INP/'chembl37_dpp4_ic50_compound_medians.csv'
LIB=OUT/'chembl37_full_catalog_prefiltered_candidates.csv.gz'
SCORED=OUT/'chembl37_full_catalog_dpp4_qsar_scored.csv.gz'
QUEUE=OUT/'chembl37_dpp4_qsar_predicted_ge7_priority_queue.csv.gz'
SHORT=OUT/'dpp4_shortlist_review_10.csv'
GEN=rdFingerprintGenerator.GetMorganGenerator(radius=2,fpSize=2048)

def fp(smiles):
 m=Chem.MolFromSmiles(str(smiles))
 return GEN.GetFingerprint(m) if m is not None else None

def main():
 train=pd.read_csv(TRAIN)
 train_fps=[fp(s) for s in train.canonical_smiles]
 groups=[]
 for name,path in [('priority_top100',OUT/'dpp4_top100_gnina_review.csv'),('low_qsar_panel_above_p95',OUT/'dpp4_low_qsar_gnina_above_priority_p95_review.csv'),('shortlist',SHORT)]:
  d=pd.read_csv(path,encoding='utf-8-sig' if name=='shortlist' else 'utf-8')
  d=d.copy(); d['similarity_review_group']=name; groups.append(d)
 candidates=pd.concat(groups,ignore_index=True,sort=False)
 simrows=[]; nearrows=[]
 for _,r in candidates.iterrows():
  q=fp(r.canonical_smiles)
  if q is None: continue
  sims=DataStructs.BulkTanimotoSimilarity(q,train_fps)
  order=np.argsort(sims)[-5:][::-1]
  for rank,i in enumerate(order,start=1):
   tr=train.iloc[int(i)]
   if rank==1:
    simrows.append({'molecule_chembl_id':r.molecule_chembl_id,'similarity_review_group':r.similarity_review_group,
      'predicted_pchembl_dpp4_qsar':r.get('predicted_pchembl_dpp4_qsar',np.nan),
      'best_CNN_VS':r.get('best_CNN_VS',np.nan),'max_morgan_tanimoto_to_qsar_train':float(sims[i]),
      'nearest_training_molecule_chembl_id':tr.molecule_chembl_id,
      'nearest_training_median_pchembl':float(tr.median_pchembl_value),
      'nearest_training_smiles':tr.canonical_smiles})
   if r.similarity_review_group=='shortlist':
    nearrows.append({'query_molecule_chembl_id':r.molecule_chembl_id,'nearest_rank':rank,
      'training_molecule_chembl_id':tr.molecule_chembl_id,'morgan_tanimoto':float(sims[i]),
      'training_median_pchembl':float(tr.median_pchembl_value),'training_canonical_smiles':tr.canonical_smiles})
 sim=pd.DataFrame(simrows)
 sim.to_csv(OUT/'dpp4_review_sets_training_similarity.csv',index=False,encoding='utf-8-sig')
 pd.DataFrame(nearrows).to_csv(OUT/'dpp4_shortlist_top5_qsar_training_neighbors.csv',index=False,encoding='utf-8-sig')
 # Audit training molecules accidentally present in the screening population.
 tr_ids=train[['molecule_chembl_id','median_pchembl_value']]
 library=pd.read_csv(LIB,usecols=['molecule_chembl_id'])
 scored=pd.read_csv(SCORED,usecols=['molecule_chembl_id','predicted_pchembl_dpp4_qsar'])
 queue=pd.read_csv(QUEUE)
 queue_for_merge=queue[['molecule_chembl_id','predicted_pchembl_dpp4_qsar']].rename(columns={'predicted_pchembl_dpp4_qsar':'priority_queue_saved_score'})
 nontraining_queue=queue[~queue.molecule_chembl_id.isin(set(train.molecule_chembl_id))].copy()
 nontraining_queue.to_csv(OUT/'dpp4_nontraining_qsar_priority_queue.csv.gz',index=False,compression='gzip')
 integ=pd.read_csv(OUT/'dpp4_integrated_priority_results.csv.gz')
 raw_summary=json.loads((OUT/'dpp4_integrated_screening_summary.json').read_text())
 calc_audit=json.loads((OUT/'dpp4_calculation_audit.json').read_text())
 nontraining_integrated=integ[~integ.molecule_chembl_id.isin(set(train.molecule_chembl_id))]
 ov=tr_ids.merge(library,on='molecule_chembl_id').merge(scored,on='molecule_chembl_id',how='left')
 ov=ov.merge(queue_for_merge,on='molecule_chembl_id',how='left').merge(integ[['molecule_chembl_id','best_CNN_VS','docking_status','admet_high_score_review_flags','structure_alert_count']],on='molecule_chembl_id',how='left')
 ov['predicted_minus_measured_median_pchembl']=ov.predicted_pchembl_dpp4_qsar-ov.median_pchembl_value
 ov['in_priority_queue']=ov.priority_queue_saved_score.notna()
 ov['interpretation']='Known DPP-4 IC50 training record; separate from non-training candidate ranking'
 ov.to_csv(OUT/'dpp4_training_overlap_in_screening.csv',index=False,encoding='utf-8-sig')
 short=pd.read_csv(SHORT,encoding='utf-8-sig')
 short_overlap=int(short.molecule_chembl_id.isin(set(train.molecule_chembl_id)).sum())
 summary={
  'training_source':str(TRAIN.relative_to(ROOT)),'training_compounds':int(len(train)),
  'fingerprint':'RDKit Morgan radius=2, 2048 bits; Tanimoto similarity',
  'screening_library_rows':int(len(library)),
  'nontraining_screening_pool_rows_after_excluding_all_qsar_training_ids':int(len(library)-len(ov)),
  'raw_qsar_ge7_priority_queue_rows':int(len(queue)),
  'nontraining_qsar_ge7_priority_queue_rows_after_excluding_training_ids':int(len(nontraining_queue)),
  'nontraining_full_precision_ge7_count_after_excluding_training_queue_ids':int(calc_audit['qsar_full_library']['strict_full_precision_ge7_count_from_run_summary']-ov.in_priority_queue.sum()),
  'nontraining_saved_rounding_boundary_overinclusions':int(calc_audit['qsar_full_library']['rounding_boundary_extra_count']),
  'training_compounds_in_screening_library':int(len(ov)),
  'overlap_measured_median_pchembl_below_6':int((ov.median_pchembl_value<6).sum()),
  'overlap_measured_median_pchembl_at_least_6':int((ov.median_pchembl_value>=6).sum()),
  'training_compounds_in_qsar_ge7_priority_queue':int(ov.in_priority_queue.sum()),
  'training_compounds_with_priority_qsar_ge7':int((ov.predicted_pchembl_dpp4_qsar>=7).sum()),
  'overlap_priority_calculations_with_gnina_score':int(ov.loc[ov.in_priority_queue,'best_CNN_VS'].notna().sum()),
  'overlap_priority_calculations_with_admet':int(ov.loc[ov.in_priority_queue,'admet_high_score_review_flags'].notna().sum()),
  'shortlist_training_id_overlap':short_overlap,
  'raw_priority_gnina_scored_rows':int(raw_summary['gnina_scored_ids_including_recovered']),
  'raw_priority_unscored_gnina_rows':int(raw_summary['gnina_missing_ids']),
  'nontraining_priority_gnina_scored_rows':int(nontraining_integrated.best_CNN_VS.notna().sum()),
  'nontraining_priority_admet_rows':int(len(nontraining_queue)),
  'nontraining_priority_unscored_gnina_rows':int(len(nontraining_queue)-nontraining_integrated.best_CNN_VS.notna().sum()),
  'shortlist_max_similarity_summary_by_group':{},
  'interpretation':'Similarity describes structural proximity and is not a calibrated uncertainty estimate or an activity cutoff. Five known training compounds entered the QSAR>=7 downstream queue; retain their calculations but separate them from the non-training candidate queue.',
  'scaffold_cv_metrics':json.loads((OUT/'dpp4_qsar_scaffold_cv_summary.json').read_text())['pooled_scaffold_cv_metrics']}
 for group,d in sim.groupby('similarity_review_group'):
  vals=d.max_morgan_tanimoto_to_qsar_train
  summary['shortlist_max_similarity_summary_by_group'][group]={'n':int(len(vals)),'median':float(vals.median()),'q1':float(vals.quantile(.25)),'q3':float(vals.quantile(.75)),'min':float(vals.min()),'max':float(vals.max())}
 (OUT/'dpp4_qsar_applicability_and_leakage_audit.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
 # Show training-neighbor similarity for 10 shortlisted structures; no cutoff is asserted.
 ds=sim[sim.similarity_review_group=='shortlist'].sort_values('max_morgan_tanimoto_to_qsar_train')
 colors=['#E07A33' if float(v)<7 else '#3B6FB6' for v in ds.predicted_pchembl_dpp4_qsar]
 fig,ax=plt.subplots(figsize=(9,5.5),layout='constrained')
 y=np.arange(len(ds)); ax.scatter(ds.max_morgan_tanimoto_to_qsar_train,y,c=colors,s=55,edgecolor='white',linewidth=.6,zorder=3)
 ax.set_yticks(y,ds.molecule_chembl_id); ax.set_xlim(0,1.02); ax.set_xlabel('Maximum Morgan radius-2 Tanimoto similarity to QSAR training set'); ax.set_title('Shortlist proximity to DPP-4 QSAR training chemistry')
 ax.grid(axis='x',alpha=.25)
 for yy,(_,r) in zip(y,ds.iterrows()):
  simval=r.max_morgan_tanimoto_to_qsar_train
  if simval>0.78: ax.text(simval-.012,yy,f"{r.nearest_training_molecule_chembl_id} ({r.nearest_training_median_pchembl:.2f})",va='center',ha='right',fontsize=7)
  else: ax.text(simval+.012,yy,f"{r.nearest_training_molecule_chembl_id} ({r.nearest_training_median_pchembl:.2f})",va='center',ha='left',fontsize=7)
 from matplotlib.lines import Line2D
 ax.legend(handles=[Line2D([0],[0],marker='o',color='w',markerfacecolor='#3B6FB6',label='QSAR priority group',markersize=8),Line2D([0],[0],marker='o',color='w',markerfacecolor='#E07A33',label='Low-QSAR expansion',markersize=8)],frameon=False,loc='lower right')
 fig.savefig(OUT/'figures'/'dpp4_shortlist_training_similarity.png',dpi=220); plt.close(fig)
 print(json.dumps(summary,indent=2))
 print('training compounds entering queue:')
 print(ov[ov.in_priority_queue][['molecule_chembl_id','median_pchembl_value','predicted_pchembl_dpp4_qsar','best_CNN_VS','docking_status']].to_string(index=False))
 print('shortlist similarity:')
 print(sim[sim.similarity_review_group=='shortlist'][['molecule_chembl_id','predicted_pchembl_dpp4_qsar','max_morgan_tanimoto_to_qsar_train','nearest_training_molecule_chembl_id','nearest_training_median_pchembl']].to_string(index=False))
if __name__=='__main__':main()
