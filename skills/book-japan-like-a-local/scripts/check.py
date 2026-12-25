"""Offline, standard library only. No site access or booking actions."""
import sys, json
from datetime import datetime, date, timedelta, timezone
from urllib.parse import urlsplit

JST = timezone(timedelta(hours=9))
def require(ok, why):
    if not ok:
        raise ValueError(why)

def audit(q, now):
    start, end = (date.fromisoformat(q[k]) for k in ('start','end'))
    n = q['people']
    require(type(n) is int and n > 0 and start <= end, 'invalid request')
    cap = q.get('cap_pp')
    require(cap is None or type(cap) is int and cap >= 0, 'cap_pp')
    out, seen = [], set()
    for r in q['rows']:
        d = date.fromisoformat(r['day'])
        require(start <= d <= end and type(r['people']) is int and r['people']==n, 'date or party mismatch')
        for key in ('branch','source','proof','channel','plan'):
            require(isinstance(r[key],str) and r[key].strip(), key)
        u = urlsplit(r['source'])
        require(u.scheme=='https' and u.hostname and not u.username, 'source')
        stamp = datetime.fromisoformat(r['checked'])
        require(stamp.utcoffset()==JST.utcoffset(None) and stamp<=now,'bad JST timestamp')
        state = r['state']
        require(state in ('selectable','no_online','request','blocked','unknown','manual'), 'state')
        when = r.get('time')
        slot = datetime.strptime(r['day']+' '+when,'%Y-%m-%d %H:%M').replace(tzinfo=JST) if when else None
        if state=='selectable':
            require(slot and slot>stamp and r.get('party_verified') is True, 'missing party/slot evidence')
            host = u.hostname.lower()
            engine = ''.join(r['channel'].lower().split())
            require('tablecheck' not in engine and 'テーブルチェック' not in engine,'manual channel')
            require(not (host=='tablecheck.com' or host.endswith('.tablecheck.com')), 'manual channel')
        money = [r.get(k) for k in ('meal_pp','extra_total','fee_pp')]
        require(all(v is None or type(v) is int and v>=0 for v in money),'money')
        meal, extra, fee = money
        if fee==0:
            require(urlsplit(r.get('fee_source') or '').hostname and
                    str(r.get('fee_proof') or '').strip(), 'zero fee needs evidence')
        floor = (meal or 0)*n+(extra or 0)+(fee or 0)*n
        total = None if None in money else floor
        if state=='selectable':
            if q.get("historical") or slot<=now or now-stamp>timedelta(minutes=5):
                state='recheck'
            elif r.get('fits') is not True or cap is not None and (total is None or total>cap*n):
                state='outside' if cap is not None and floor>cap*n else 'verify'
        key = tuple(r.get(k) for k in ('branch','channel','day','time','plan'))
        require(key not in seen,'duplicate route, keep latest check only')
        seen.add(key)
        out.append(dict(r,result=state,total=total,fee_total=None if fee is None else fee*n))
    def order(row):
        fee = row['fee_total']
        return (row['result']!='selectable',fee!=0,fee is None,fee or 0,row['total'] is None,row['total'] or 0)
    return sorted(out,key=order)

if __name__=='__main__':
    try:
        print(json.dumps(audit(json.load(sys.stdin),datetime.now(JST)),ensure_ascii=False,indent=2))
    except (KeyError,ValueError,TypeError,AttributeError,OverflowError) as e:
        sys.exit('Check input: '+str(e))
