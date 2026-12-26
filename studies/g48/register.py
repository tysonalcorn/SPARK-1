# SPDX-License-Identifier: MIT
"""Delta only. No canonical procurement update. Map geometry to comparison groups."""
from core import *
import re
def record():
    groups=[];pairs=[];seen=set()
    def group(srcs,pattern,part,qty,unit,route,note,link='',price=None):
        pieces=[]
        for stem in srcs.split():
            for r in data(stem):
                if re.fullmatch(pattern,r['id']):
                    key=(stem,r['id'])
                    assert key not in seen,key
                    pieces.append(key);seen.add(key)
        assert pieces,(srcs,part)
        key='G48-%02d'%(len(groups)+1)
        for k,n in pieces:pairs.append(dict(group=key,model=k,occurrence=n))
        priced=price is not None
        srcname=srcs.split()[0]
        src=link or 'results/'+srcname+'.step'
        groups.append(dict(id=key,scope=srcname,part=part,route=route,qty=qty,unit=unit,currency='USD' if priced else 'TBD',
             pack_qty=1 if priced else 'TBD',order_packs=qty if priced else 'TBD',pack_price=price if priced else 'TBD',
             extended='%.2f'%(qty*price) if priced else 'TBD',source=src,note=note,evidence_date='2026-12-26',rollup='EXCLUDED'))
    def g(pattern,part,qty,unit='part',route='machine',note='Hold dimensions and material condition.',link='',price=None):
        group('hardware',pattern,part,qty,unit,route,note,link,price)
    g('._B30','BOOANT 48 V 30 Ah 13S6P Samsung 50G 50A reference',2,'pack','compare','Replaces G47 reference in place. D orientation, model, certification and price option require confirmation. No charger.','https://booant.com/products/48v-30ah-ebike-battery-pvc',649.99)
    g('._(SB50|XT60|tail)','Pack end, protected charge and discharge provisions',2,'set','hold','Three reservations per side. Check supplied pigtails before ordering any cable.')
    g('._(pad|upperpad.)','Insulating lower foot and two bridge pads',2,'set','hold','Different D and U thickness stack. Actual compression and creep missing.')
    g('D_AM.*','D electronics and end allowance',1,'assembly','hold','Retained electronics group. Internal controllers require a separate drive BOM. No price on an envelope.')
    g('D_DC24.*','RSD-300C-24 D-only converter and terminal allowance',1,'converter','reference','EE47 and G47 retained price. No separate terminal purchase implied. Derating unresolved.','https://us.rs-online.com/product/mean-well/rsd-300c-24/70273000/',203.97)
    g('D_isolator','237 x 100 x 3 control isolator',1,'piece','hold')
    for side,depth,h in [('D',99,151),('U',159,91)]:
        g(side+'_wing.*',side+' registered Al wings',2)
        g(side+'_(floor|roof)',side+f' 451 x {depth} x 3 bed and roof',2,'plate','machine','One each, distinct hole schedules.')
        g(side+'_guide.',side+' paired metal guides with lock and lid pads',2)
        g(side+'_sled',side+f' 423 x {depth-3} x 3 sled with integral ribs',1)
        g(side+'_strap.0',side+f' 30 x 8 x {h} rear tie',2)
        g(side+'_strap.1',side+f' 30 x 8 x {h} front tie with draw boss',2)
        g(side+'_bridge.',side+f' 30 x {depth-3} x 4 hold-down',2)
    g('._latch.','Keyed steel guide stops',4)
    g('._toe-?47','Keyed independent toe plates',4)
    g('D_rack[01]','D upper frame risers',2)
    g('D_thermal','D 341 x 100 x 3 thermal plate',1)
    for pattern,n,qty in [('._(bed|base_M4|deck_M4|racktop|rackbase).*','M4 x 10 flat',44),('._latch_M5.*','M5 x 16 socket',4),
        ('._toe_M4.*','M4 x 14 socket',4),('._M3top.*','M3 x 10 socket',16),('._M3base.*','M3 x 10 flat',16)]:
        g(pattern,n,qty,'screw','hold','Gauge only. Require actual recess, head seat, proof and engagement.')
    for pat,title,qty in [('._M4shell.*','M4 x 14 low head',8),('tower_M4.*','M4 x 16 low head',4)]:
        group('covers',pat,title,qty,'screw','hold','Optional recess gauges. Captive detail missing.')
    for k in ['D','U','tower']:
        group('covers',k+'_.*_lid',k+' fore and aft covers',2,'half','print study','No plate approval. Don’t add material to a global spool estimate twice.')
    for pat,title,qty in [('.*wall','Machined Al carrier cheeks with added holes',2),('.*stub','Registered steel axle and flange',2),('.*plate','Steel bridge 40 x 52 x 6',2),('.*M6.*','M6 x 25 socket, additional keeper screws only',4),('.*inboard','M12 x 30 socket, inner keeper',2)]:
        group('keeper',pat,title,qty,'screw' if title.startswith(('M6','M12'))else 'part','review','Replaces G47 wall and stub group. Verify actual head, thread and registration.')
    group('pilot','.*plate','P single-piece 17-4 H1075 keeper and register',2,'keeper','option','Evaluate certified bar. Alternative to the installed plate, never additive.','https://www.rolledalloys.com/products/stainless-steel/17-4/')
    group('pilot','.*stub','P counterbored outer stub',2,'axle','option','Requires P pilot and revised central bolt.')
    group('pilot','.*inboard','M12 x 40 socket',2,'screw','option','P only, replaces M12 x 30.')
    group('deep','.*plate','Counterbored steel plate 10 thick',2,'keeper','rejected','0.9 mm ligament. Excluded alternative.')
    group('deep','.*inboard','M12 x 35 low head gauge',2,'screw','rejected','No substitution of proof ratings.','https://www.unbrakousa.com/details/item?itemID=103552')
    group('receiver','.*','Bench receiver and two rail pairs',1,'fixture','fixture','U configuration shown. D short variant. 31 study bodies. No physical rating or complete accessory list.')
    group('locator','.*','Guide and pilot replacement sets including jig head',2,'set','fixture option','Five replacement parts per side. Tight tolerances remain. Never stack with standard guides.')
    assert len(seen)==sum(len(data(k))for k in ('hardware','covers','keeper','deep','pilot','receiver','locator'))==221
    for g in groups:
        if g['unit'] in ('part','plate','screw','half','axle','keeper','pack'):
            assert sum(r['group']==g['id']for r in pairs)==g['qty'],g
    save('comparison_map',pairs)
    write(home,'delta',groups)
if __name__=='__main__':record()
