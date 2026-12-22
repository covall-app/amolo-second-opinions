# More lives for question 1: rough patches close together, getting worse after settling, illnesses that end. Made-up people only.
#   python3 more_people.py rule/notice_week.py path/to/yours.py   (any number of rules; % of people told)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import people as P
from multiprocessing import get_context
R=[os.path.abspath(x) for x in sys.argv[1:]]
if __name__=='__main__':
    N=300; pool=get_context('spawn').Pool(6)
    def f(weeks,a,b,spells=(),slide=None): return [100*sum(any(a<=w<b for w in q) for q in pool.map(P.told,[(r,s+9000,weeks,spells,slide) for s in range(N)],chunksize=25))/N for r in R]
    p=lambda n,v:print(f"{n:78}"+''.join(f"{x:8.0f}" for x in v))
    print(f"{'':78}{' '.join(x[-10:-3] for x in sys.argv[1:])}")
    for name,m in (('four things',P.PATCH),('four, gentler',P.GENTLE),('steps and sleep',P.SMALL)):
        for gap in (2,4,6,10):
            a=14; b=a+3+gap; p(f'rough 3 weeks, {gap} ordinary, rough 3 weeks again ({name}): second told',f(b+3,b,b+3,((a,a+3,m),(b,b+3,m))))
    p('no first patch: the same second patch told (weeks 21 to 23)',f(24,21,24,((21,24,P.PATCH),)))
    worse=dict(steps=.85,sleep=.90,resting=1.04,hrv=.90)
    for g in (6,10): p(f'a lasting change in week 14, then worse again for good {g} weeks on: told',f(14+g+4,14+g,14+g+4,((14,999,P.GENTLE),(14+g,999,worse))))
    for g in (4,10): p(f'rough 3 weeks, then a slow slide over 16 weeks starting {g} weeks on: told',f(17+g+18,17+g+3,99,((14,17,P.PATCH),),(17+g,16,P.SLIDE)))
    for g in (4,10): p(f'  the same with a gentle slide',f(17+g+18,17+g+3,99,((14,17,P.PATCH),),(17+g,16,dict(steps=.84,sleep=.88,resting=1.05,hrv=.86))))
    ILL=dict(steps=.60,sleep=.85,resting=1.10,hrv=.75)
    for n in (4,6,8):
        for gap in (2,4,5): b=10+n+gap; p(f'ill {n} weeks, {gap} well, then rough 3 weeks: told',f(b+3,b,b+3,((10,10+n,ILL),(b,b+3,P.PATCH))))
    p('nothing at all, 4 weeks (chance)',f(27,23,27)); p('nothing at all, 15 weeks (chance)',f(39,24,99))
