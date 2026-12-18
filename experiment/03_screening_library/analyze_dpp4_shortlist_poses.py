from __future__ import annotations
import gzip, json, time
from pathlib import Path
import numpy as np
import pandas as pd
import requests
import matplotlib.pyplot as plt
from rdkit import Chem, rdBase

rdBase.DisableLog('rdApp.*')
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'experiment/03_screening_library'
OUT=BASE/'output'
QUEUE=OUT/'chembl37_dpp4_qsar_predicted_ge7_priority_queue.csv.gz'
PANEL=OUT/'chembl37_dpp4_low_qsar_expansion_panel.csv.gz'
GNINA=OUT/'dpp4_gnina_queue'
RECEPTOR=ROOT/'experiment/01_structure_validation/input/2iit_chainA_receptor_raw.pdb'
SHORT=OUT/'dpp4_shortlist_review_10.csv'
KEY=[125,205,206,209,357,547,630,631,656,659,662,666,710,711,740]


def read_protein(path):
    atoms=[]
    for line in path.read_text().splitlines():
        if not line.startswith('ATOM  '): continue
        element=line[76:78].strip().upper()
        if element in ('H','D'): continue
        try:
            atoms.append({'name':line[12:16].strip(),'resname':line[17:20].strip(),
              'chain':line[21].strip(),'resid':int(line[22:26]),
              'element':element,'xyz':[float(line[30:38]),float(line[38:46]),float(line[46:54])]})
        except ValueError: continue
    return atoms


def queue_location(mid, group):
    if str(group).startswith('QSAR'):
        q=pd.read_csv(QUEUE,usecols=['molecule_chembl_id'])
        folder='qsar_ge7_full'
    else:
        q=pd.read_csv(PANEL,usecols=['molecule_chembl_id'])
        folder='qsar_below7_expansion_900'
    idx=q.index[q.molecule_chembl_id.astype(str)==mid]
    if len(idx)!=1: raise ValueError(f'{mid}: expected one queue row, got {len(idx)}')
    manifest=json.loads((GNINA/folder/'preparation_manifest.json').read_text())
    chunk=int(idx[0])//int(manifest['chunk_size'])+1
    return GNINA/folder/f'ligands_{chunk:05d}_gnina.sdf'


def best_pose(path, mid):
    poses=[]
    for mol in Chem.SDMolSupplier(str(path),removeHs=False,sanitize=False):
        if mol is None or not mol.HasProp('molecule_chembl_id') or mol.GetProp('molecule_chembl_id')!=mid: continue
        poses.append(mol)
    if not poses: raise ValueError(f'No docking pose for {mid} in {path}')
    return max(poses,key=lambda m:float(m.GetProp('CNN_VS'))),len(poses)


def chembl_activity(mid):
    sess=requests.Session(); url='https://www.ebi.ac.uk/chembl/api/data/activity.json'
    params={'molecule_chembl_id':mid,'limit':1000}
    all_a=[]
    while True:
        r=None
        for attempt in range(5):
            try:
                r=sess.get(url,params=params,timeout=60)
                if r.status_code>=500: raise requests.HTTPError(f'ChEMBL API {r.status_code}')
                r.raise_for_status(); break
            except (requests.RequestException,ValueError):
                if attempt==4: raise
                time.sleep(2**attempt)
        j=r.json()
        all_a.extend(j.get('activities',[])); nxt=j.get('page_meta',{}).get('next')
        if not nxt: break
        url='https://www.ebi.ac.uk'+nxt; params={}
    human=[a for a in all_a if a.get('target_chembl_id')=='CHEMBL284']
    dpp4=[a for a in all_a if 'dipeptidyl peptidase 4' in str(a.get('target_pref_name','')).lower()]
    return all_a,human,dpp4


def main():
    cand=pd.read_csv(SHORT,encoding='utf-8-sig')
    protein=read_protein(RECEPTOR)
    prot_xyz=np.asarray([a['xyz'] for a in protein],float)
    residues={}
    for i,a in enumerate(protein): residues.setdefault((a['chain'],a['resid'],a['resname']),[]).append(i)
    best_sdf=OUT/'dpp4_shortlist_best_poses.sdf'; writer=Chem.SDWriter(str(best_sdf))
    rows=[]; detail=[]; activity=[]
    for _,r in cand.iterrows():
        mid=r.molecule_chembl_id; sdf=queue_location(mid,r.review_group)
        mol,nposes=best_pose(sdf,mid); mol.SetProp('shortlist_group',str(r.review_group))
        mol.SetProp('selected_by','maximum CNN_VS pose among GNINA output modes')
        writer.write(mol)
        lig_atoms=[a.GetIdx() for a in mol.GetAtoms() if a.GetSymbol().upper() not in ('H','D')]
        lig_xyz=np.asarray(mol.GetConformer().GetPositions())[lig_atoms]
        pidx=[i for i,a in enumerate(protein) if a['resid'] in KEY]
        # Pairwise distance matrix, ligand heavy atoms x protein heavy atoms.
        delta=lig_xyz[:,None,:]-prot_xyz[None,:,:]
        dist=np.sqrt(np.einsum('ijk,ijk->ij',delta,delta))
        near=[]
        for key,ids in residues.items():
            sub=dist[:,ids]
            md=float(sub.min())
            if md<=5.0:
                li,pi=np.unravel_index(sub.argmin(),sub.shape)
                near.append((key,md,lig_atoms[li],ids[pi]))
                detail.append({'molecule_chembl_id':mid,'review_group':r.review_group,'chain':key[0],
                  'residue_number':key[1],'residue_name':key[2],'minimum_heavy_atom_distance_A':md,
                  'ligand_atom_index':lig_atoms[li],'protein_atom_name':protein[ids[pi]]['name'],
                  'contact_lt_3_5A':md<3.5,'contact_lt_4A':md<4.0,'contact_lt_5A':md<=5.0})
        keymins={}
        for resid in KEY:
            inds=[i for i,a in enumerate(protein) if a['resid']==resid]
            resname=protein[inds[0]]['resname'] if inds else 'NA'
            keymins[f'{resname}{resid}_min_A']=float(dist[:,inds].min()) if inds else np.nan
        # N/O/S close atom pairs are a geometric polar-contact screen only.
        pol=[]
        for li in lig_atoms:
            le=mol.GetAtomWithIdx(li).GetSymbol().upper()
            if le not in ('N','O','S'): continue
            for pi,a in enumerate(protein):
                if a['element'] not in ('N','O','S'): continue
                dd=float(np.linalg.norm(np.asarray(mol.GetConformer().GetAtomPosition(li))-prot_xyz[pi]))
                if dd<3.5: pol.append((dd,li,a))
        rows.append({'molecule_chembl_id':mid,'review_group':r.review_group,'source_docked_sdf':str(sdf.relative_to(ROOT)),
          'pose_count':nposes,'selected_pose_CNN_VS':float(mol.GetProp('CNN_VS')),
          'CNNscore':float(mol.GetProp('CNNscore')),'CNNaffinity':float(mol.GetProp('CNNaffinity')),
          'minimizedAffinity':float(mol.GetProp('minimizedAffinity')),
          'residues_with_heavy_atom_distance_le_5A':len(near),
          'residues_with_distance_lt_3_5A':sum(d<3.5 for _,d,_,_ in near),
          'polar_NOS_pairs_lt_3_5A_count':len(pol),
          'nearest_polar_pairs':'; '.join(f"lig{li}-{a['resname']}{a['resid']}:{a['name']} {d:.2f}A" for d,li,a in sorted(pol)[:8]),**keymins})
        all_a,human,dpp4=chembl_activity(mid)
        activity.append({'molecule_chembl_id':mid,'ChEMBL_activity_record_count':len(all_a),
          'human_DPP4_target_id':'CHEMBL284','human_DPP4_activity_record_count':len(human),
          'any_species_DPP4_activity_record_count':len(dpp4),
          'other_reported_target_names':'; '.join(sorted({str(a.get('target_pref_name')) for a in all_a if a.get('target_pref_name')})),
          'human_DPP4_activity_records_json':json.dumps(human,ensure_ascii=False)})
        time.sleep(.15)
    writer.close()
    pd.DataFrame(rows).to_csv(OUT/'dpp4_shortlist_pose_review.csv',index=False,encoding='utf-8-sig')
    pd.DataFrame(detail).to_csv(OUT/'dpp4_shortlist_residue_contacts.csv',index=False,encoding='utf-8-sig')
    pd.DataFrame(activity).to_csv(OUT/'dpp4_shortlist_chembl_activity_crosscheck.csv',index=False,encoding='utf-8-sig')
    status=requests.get('https://www.ebi.ac.uk/chembl/api/data/status.json',timeout=60); status.raise_for_status()
    (OUT/'dpp4_shortlist_chembl_api_status.json').write_text(json.dumps({'retrieved_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'status':status.json()},indent=2),encoding='utf-8')
    # Heatmap of nearest heavy-atom distances to established DPP-4 binding-site residues.
    rs=[f'{a[0]}{a[1]}' for a in [("ARG",125),("GLU",205),("GLU",206),("PHE",357),("TYR",547),("SER",630),("TYR",631),("VAL",656),("TRP",659),("TYR",662),("TYR",666),("ASN",710),("VAL",711),("HIS",740)]]
    mat=np.array([[float(row.get(f'{label}_min_A',np.nan)) for label in rs] for row in rows])
    fig,ax=plt.subplots(figsize=(12,6),layout='constrained')
    im=ax.imshow(np.clip(mat,2.5,8),aspect='auto',cmap='viridis_r',vmin=2.5,vmax=8)
    ax.set_xticks(range(len(rs)),rs,rotation=45,ha='right'); ax.set_yticks(range(len(rows)),[x['molecule_chembl_id'] for x in rows])
    ax.set_title('Minimum heavy-atom distances in selected GNINA poses')
    ax.set_xlabel('DPP-4 active-site residues'); ax.set_ylabel('Shortlist compound')
    for i in range(len(rows)):
        for j in range(len(rs)):
            if np.isfinite(mat[i,j]) and mat[i,j]<=5.0: ax.text(j,i,f'{mat[i,j]:.1f}',ha='center',va='center',fontsize=7,color='white' if mat[i,j]<4.3 else 'black')
    cb=fig.colorbar(im,ax=ax); cb.set_label('Minimum heavy-atom distance (?), clipped at 8 ?')
    fig.savefig(OUT/'figures'/'dpp4_shortlist_pose_contact_heatmap.png',dpi=220); plt.close(fig)
    print(pd.DataFrame(rows)[['molecule_chembl_id','selected_pose_CNN_VS','residues_with_heavy_atom_distance_le_5A','polar_NOS_pairs_lt_3_5A_count']].to_string(index=False))
    print('Human DPP-4 activity counts:',{a['molecule_chembl_id']:a['human_DPP4_activity_record_count'] for a in activity})

if __name__=='__main__': main()
