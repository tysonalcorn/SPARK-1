"""Incremental comparison for one S36 parked assembly. USD commercial references and estimates."""
import csv,hashlib,sys
from pathlib import Path
from decimal import Decimal as D
def rows(f):return list(csv.DictReader(Path(f).open()))
def emit(f,records):
    with Path(f).open('w')as fp:
        w=csv.DictWriter(fp,fieldnames=list(records[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(records)
def pinned(f,h):
    p=Path(f)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h
    return rows(p)
def apply(path,body):
    orders=pinned(path,'dd6ac40b3adf6be0aa82cfc37b8086a716e99d420e183e05d6c0d3387874868c')
    x=pinned('../l11/home/overlap.csv','5de058fbe056f53e5dc3432718a89f66c147c4fe53b2a1fb1f965acc3dc1b3b4')
    frame=pinned(body,'4e8cd04508dbd3688e48d14b34fbe828a74eb1c071c9432ab1129ca24ade765e')
    groups={r['canonical_group']:r['system']for r in x if r['canonical_class']=='PRICED_BUY'and r['system'] in ('Head','Audio')}
    overlap=[]
    for r in orders:
        k=r['order_id']
        if k not in groups:continue
        dollars=D(r['extended_price'])
        retired=dollars if k in ('S30-B040','S30-B041','S30-B042') else dollars/2 if k=='S30-B036'else D(0)
        status='Keep pitch only'if k=='S30-B036'else 'Prior drive only'if retired else 'Keep pending cable review'if k=='E-Y0'else 'Existing group'
        overlap.append(dict(area=groups[k],order_id=k,prior_usd=dollars,displaced_reference_usd=retired,carried_group_usd=dollars-retired,action=status))
    emit('cost/shared.csv',overlap)
    assert len(overlap)==43 and sum(i['prior_usd']for i in overlap)==D('383.8629')
    assert sum(i['carried_group_usd']for i in overlap)==D('307.2629')
    fast=rows('quotes/fasteners.csv')
    new=rows('results/new.csv')
    jobs={r['group']:r for r in rows('cost/operation.csv')if r['scenario']=='grouped_nested'}
    parts=[];seen=set()
    def add(group,ids,qty,kind,model,unit,price,link,action='Review'):
        assert not(set(ids)&seen)
        seen.update(ids)
        parts.append(dict(group=group,action=action,method=kind,reference=model,quantity=qty,unit=unit,
                          reference_total_USD=price,date='2026-12-25',source=link,count=len(ids),CAD_ids='|'.join(sorted(ids))))
    select=lambda *prefix:[r['id']for r in new if r['id'].startswith(tuple('U13_'+k for k in prefix))]
    for i,choices in enumerate([['HRP85','turn'],['iCL57']]):
        r=rows('cost/drive.csv')[i]
        add('C0'+str(i+1),select(*choices),1,'catalog',r['model'],'ea',r['list_usd'],r['price_source'])
    for k,choices in enumerate([['input_','socket_'],['cover_','output_'],['park_'],['case_0','case_1','case_2','case_3'],['case_washer'],['washer_'],['rib_'],['tee_']]):
        f=fast[k];ids=select(*choices)
        assert len(ids)==int(f['qty'])
        add(f['lot'],ids,len(ids),'catalog',f['model'],'ea',f['extended_usd'],f['source'])
    for k,v in jobs.items():
        ids=select(k)
        assert len(ids)==int(v['qty'])
        add(k,ids,len(ids),'process only',k,'ea',v['usd'],'cost/operation.csv')
    assert seen=={r['id']for r in new}
    add('CAP',[r['id']for r in rows('results/seats.csv')],16,'modify eight retained panels','nut seats','site','TBD','insert.py','Modify')
    add('U24',[r['id']for r in frame if r['id'].startswith('U24_neck')],6,'retire in study only','old frame screws','ea','TBD','S36 installed.csv','Omit')
    add('L12',[r['id']for r in rows('results/old.csv')if r['action']=='remove'],152,'prior branch removed','drive and mounts','record','TBD','cost/split.csv','Omit')
    emit('delta.csv',parts)
    total=sum(D(r['extended_usd'])for r in fast)
    assert total==D('11.96')
    summary=[]
    for i in rows('cost/scenario.csv'):
        old=D(i['l12_usd']);final=D(i['before_new_fasteners_usd'])+total
        saving=old-final
        summary.append(dict(case=i['scenario'],l12=old,drive_pair_included=D('209.56'),add_fasteners=total,partial_usd=round(final,2),
             difference_usd=round(saving,2),saving_pct=round(100*saving/old,3),allowance_to_25pct=round(old*D('.75')-final,2)))
    emit('cost/compare.csv',summary)
    print(summary)
if __name__=='__main__':apply(*sys.argv[1:])
