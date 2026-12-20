from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from rdkit import Chem, rdBase
rdBase.DisableLog('rdApp.*')
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'experiment/03_screening_library'
OUT=BASE/'output'
sys.path.insert(0,str(BASE))
from analyze_dpp4_shortlist_poses import queue_location, read_protein
KEY=[125,205,206,357,547,630,656,659,662,666,710,711,740]
COLUMN_RENAMES={
 '?? ??':'candidate_role',
 '?? Morgan ???':'max_training_Morgan_Tanimoto',
 '?? ??? ????':'nearest_training_molecule_chembl_id',
 '???? ?? median pChEMBL':'nearest_training_median_pChEMBL',
 'ADMET ?? ?':'ADMET_high_score_review_flags',
 '?? ?? ?':'structure_alert_count',
 '?? ???':'Solubility_AqSolDB_log10_mol_L',
 'Glu205 ?':'distance_to_Glu205_A',
 'Glu206 ?':'distance_to_Glu206_A',
 'Ser630 ?':'distance_to_Ser630_A',
 '?? ?? ? ??':'selection_basis',
 'QED':'RDKit_QED',
 'logP':'RDKit_Crippen_logP',
 'DILI score':'ADMET_DILI_score',
}
ROLE_RENAMES={'주 검증 우선후보':'주 우선 검토 후보'}

def get_poses(path,mid):
 out=[]
 for mol in Chem.SDMolSupplier(str(path),removeHs=False,sanitize=False):
  if mol and mol.HasProp('molecule_chembl_id') and mol.GetProp('molecule_chembl_id')==mid:
   out.append(mol)
 return out

def main():
 finalists=pd.read_csv(OUT/'dpp4_candidate_followup_tiers.csv',encoding='utf-8-sig').rename(columns=COLUMN_RENAMES)
 finalists['candidate_role']=finalists['candidate_role'].replace(ROLE_RENAMES)
 shortlist=pd.read_csv(OUT/'dpp4_shortlist_review_10.csv',encoding='utf-8-sig').set_index('molecule_chembl_id')
 protein=read_protein(ROOT/'experiment/01_structure_validation/input/2iit_chainA_receptor_raw.pdb')
 prot_xyz=np.asarray([a['xyz'] for a in protein],float)
 residues={}
 for i,a in enumerate(protein): residues.setdefault((a['chain'],a['resid'],a['resname']),[]).append(i)
 pose_rows=[]; summary=[]
 for _,c in finalists.iterrows():
  mid=c.molecule_chembl_id; group=shortlist.loc[mid,'review_group']; f=queue_location(mid,group)
  poses=get_poses(f,mid)
  poses=sorted(poses,key=lambda m:float(m.GetProp('CNN_VS')),reverse=True)
  if not poses: raise ValueError(f'No poses for {mid}')
  base_atoms=[a.GetIdx() for a in poses[0].GetAtoms() if a.GetSymbol().upper() not in ('H','D')]
  base_xyz=np.asarray(poses[0].GetConformer().GetPositions())[base_atoms]
  mode=[]
  for rank,mol in enumerate(poses,1):
   atom_idx=[a.GetIdx() for a in mol.GetAtoms() if a.GetSymbol().upper() not in ('H','D')]
   if atom_idx!=base_atoms: raise ValueError(f'Heavy atom indexing changed for {mid}')
   xyz=np.asarray(mol.GetConformer().GetPositions())[atom_idx]
   rmsd=float(np.sqrt(np.mean(np.sum((xyz-base_xyz)**2,axis=1))))
   dist=np.sqrt(np.sum((xyz[:,None,:]-prot_xyz[None,:,:])**2,axis=2))
   key_min={}
   contacts=[]
   for resid in KEY:
    atom_ids=[i for i,a in enumerate(protein) if a['resid']==resid]
    resname=protein[atom_ids[0]]['resname'] if atom_ids else 'NA'
    md=float(dist[:,atom_ids].min()) if atom_ids else np.nan
    key_min[f'{resname}{resid}_min_A']=md
    if np.isfinite(md) and md<4.0: contacts.append(f'{resname}{resid}')
   # Geometric N/O/S pairs: distances only, without donor/acceptor or angle validation.
   polar=0
   for li in atom_idx:
    if mol.GetAtomWithIdx(li).GetSymbol().upper() not in ('N','O','S'): continue
    for pi,a in enumerate(protein):
     if a['element'] in ('N','O','S') and dist[np.where(np.array(atom_idx)==li)[0][0],pi]<3.5: polar+=1
   row={'molecule_chembl_id':mid,'candidate_role':c['candidate_role'],'pose_rank_by_CNN_VS':rank,
    'CNN_VS':float(mol.GetProp('CNN_VS')),'CNNscore':float(mol.GetProp('CNNscore')),
    'CNNaffinity':float(mol.GetProp('CNNaffinity')),'minimizedAffinity':float(mol.GetProp('minimizedAffinity')),
    'heavy_atom_RMSD_to_top_pose_A':rmsd,'key_residues_with_min_distance_lt4A':';'.join(contacts),
    'key_residue_count_lt4A':len(contacts),'polar_NOS_pairs_lt3_5A':polar,**key_min}
   pose_rows.append(row); mode.append(row)
  sc=[r['CNN_VS'] for r in mode]
  summary.append({'molecule_chembl_id':mid,'candidate_role':c['candidate_role'],'pose_count':len(mode),
   'top_CNN_VS':sc[0],'second_CNN_VS':sc[1] if len(sc)>1 else np.nan,
   'third_CNN_VS':sc[2] if len(sc)>2 else np.nan,'top_minus_second_CNN_VS':sc[0]-sc[1] if len(sc)>1 else np.nan,
   'CNN_VS_range':max(sc)-min(sc),'second_pose_RMSD_to_top_A':mode[1]['heavy_atom_RMSD_to_top_pose_A'] if len(mode)>1 else np.nan,
   'third_pose_RMSD_to_top_A':mode[2]['heavy_atom_RMSD_to_top_pose_A'] if len(mode)>2 else np.nan,
   'poses_with_Glu205_min_lt4A':sum(r['GLU205_min_A']<4 for r in mode),
   'poses_with_Glu206_min_lt4A':sum(r['GLU206_min_A']<4 for r in mode),
   'poses_with_Ser630_min_lt4A':sum(r['SER630_min_A']<4 for r in mode),
   'interpretation':'Pose-mode sensitivity descriptor only; not binding stability or experimental validation'})
 pd.DataFrame(pose_rows).to_csv(OUT/'dpp4_candidate_pose_modes.csv',index=False,encoding='utf-8-sig')
 sd=pd.DataFrame(summary); sd.to_csv(OUT/'dpp4_candidate_pose_robustness.csv',index=False,encoding='utf-8-sig')
 tiers=pd.read_csv(OUT/'dpp4_candidate_followup_tiers.csv',encoding='utf-8-sig').rename(columns=COLUMN_RENAMES)
 tiers['candidate_role']=tiers['candidate_role'].replace(ROLE_RENAMES)
 add=['molecule_chembl_id','top_minus_second_CNN_VS','CNN_VS_range','second_pose_RMSD_to_top_A','third_pose_RMSD_to_top_A','poses_with_Glu205_min_lt4A','poses_with_Glu206_min_lt4A','poses_with_Ser630_min_lt4A']
 rename={'top_minus_second_CNN_VS':'pose_CNN_VS_top_minus_second','CNN_VS_range':'pose_CNN_VS_range','second_pose_RMSD_to_top_A':'pose2_heavy_atom_RMSD_A','third_pose_RMSD_to_top_A':'pose3_heavy_atom_RMSD_A','poses_with_Glu205_min_lt4A':'poses_Glu205_within4A','poses_with_Glu206_min_lt4A':'poses_Glu206_within4A','poses_with_Ser630_min_lt4A':'poses_Ser630_within4A'}
 tiers=tiers.drop(columns=[v for v in rename.values() if v in tiers.columns],errors='ignore').merge(sd[add].rename(columns=rename),on='molecule_chembl_id',how='left')
 tiers.to_csv(OUT/'dpp4_candidate_followup_tiers.csv',index=False,encoding='utf-8-sig')
 # Pose-mode CNN_VS values and pose-to-best displacement, shown without collapsing modes.
 fig,axes=plt.subplots(1,2,figsize=(11,5.5),layout='constrained')
 ids=[r['molecule_chembl_id'] for r in summary]; ys=np.arange(len(ids))
 for i,mid in enumerate(ids):
  q=pd.DataFrame([r for r in pose_rows if r['molecule_chembl_id']==mid]).sort_values('pose_rank_by_CNN_VS')
  axes[0].plot(q.pose_rank_by_CNN_VS,q.CNN_VS,marker='o',lw=1.5,ms=5,label=mid)
  axes[1].scatter(q.heavy_atom_RMSD_to_top_pose_A,q.CNN_VS,s=35)
 axes[0].set_xticks([1,2,3],['Top','2nd','3rd']); axes[0].set_ylabel('GNINA CNN_VS'); axes[0].set_xlabel('Pose rank within molecule'); axes[0].set_title('Score across the three returned poses'); axes[0].grid(alpha=.2)
 axes[1].set_xlabel('Heavy-atom RMSD to top pose (angstrom)'); axes[1].set_ylabel('GNINA CNN_VS'); axes[1].set_title('Pose displacement vs score'); axes[1].grid(alpha=.2)
 axes[0].legend(frameon=False,fontsize=7,bbox_to_anchor=(0,-.22),loc='upper left',ncol=2)
 fig.savefig(OUT/'figures'/'dpp4_candidate_pose_robustness.png',dpi=220,bbox_inches='tight'); plt.close(fig)
 print(sd[['molecule_chembl_id','top_minus_second_CNN_VS','CNN_VS_range','second_pose_RMSD_to_top_A','third_pose_RMSD_to_top_A','poses_with_Glu205_min_lt4A','poses_with_Glu206_min_lt4A','poses_with_Ser630_min_lt4A']].to_string(index=False))
if __name__=='__main__': main()

