"""Finds ads that state a bank valuation, by words only (no AI). wide(text): keep the ad, nothing may be lost.
clear(text, m2): the figure when the words leave no doubt. Every kept ad is still read one by one before it counts."""
import re
I=re.I
STEM=r'(?:შეფას\w*|შეაფას\w*|შევაფას\w*|აფასებ\w*|აფასდ\w*|appr[ae]i[sz]\w*|valuat\w*|valued|evaluat\w*|assess(?:ed|ment)\w*|estimated (?:value|at|price)|market value|оцен[еикщ]\w*|оценоч\w*)'
BANK=r'(?:ბანკ\w*|საბანკო|თიბისი\w*|თ\.?ბ\.?ს\b|თბს\w*|საქ\.? ?ბანკ\w*|ლიბერთი\w*|კრედო\w*|ბაზის\w*|\bbanks?\b|\btbc\b|\bbog\b|livo\w*|ლივო\w*|банк\w*|тбс|тибиси|ливо|official\w*|ოფიციალურ\w*|დამოუკიდებელ\w*|აუდიტ\w*|independent)'
MONEY=r'(?:\d{2,3}(?:[ .,’\']?\d{3})+|\d{2,3} ?(?:ათას\w*|thousand|тысяч\w*|тыс|k\b)|\d{3,4})'
_S,_B,_M=re.compile(STEM,I),re.compile(BANK,I),re.compile(MONEY,I)
def wide(t):
    """a valuation word, or a bank's name, within 110 letters of a money figure"""
    if not t: return False
    for m in _S.finditer(t):   # a bank and a valuation together, also without a figure ("at the bank's valuation")
        if _B.search(t[max(0,m.start()-60):m.end()+60]): return True
    for r,other in ((_S,None),(_B,re.compile(r'ღირებულ\w*|value|стоимост\w*|ფას\w*',I))):
        for m in r.finditer(t):
            s=t[max(0,m.start()-110):m.end()+110]
            if _M.search(s) and (other is None or other.search(s)): return True
    return False
LOW=re.compile(r'ნაკლებ|დაბლა|დაბალ|იაფ|ქვემოთ|ქვევით|below|less|lower|cheaper|under|ниже|дешевле|меньше|წინ\b|ago',I); ASK=re.compile(r'ფასი|ფასად|იყიდება|price|asking|цена|продаю|selling|იჯარ|rent',I)
_P=[re.compile(p,I) for p in (BANK+r'[^.\d]{0,40}'+STEM+r'[^\d]{0,45}('+MONEY+')',STEM+r'[^.\d]{0,40}'+BANK+r'[^\d]{0,45}('+MONEY+')',BANK+r'[^.\d]{0,25}('+MONEY+r')[^.]{0,25}'+STEM,STEM+r'[^\d.]{0,22}('+MONEY+')')]
def value(s,m2,tail=''):
    n=float(re.sub(r'\D','',re.match(r'[\d .,’\']+',s).group(0))); k=bool(re.search(r'ათას|thousand|тыс|k\b',s,I)); n=n*1000 if k else n
    if m2 and 600<=n<=6000 and re.search(r'კვ|მ2|მ²|კვადრ|sq|m2|m²|square|per|кв|м2|\$|დოლ|usd',tail[:30],I): n*=m2
    return n if m2 and 500<=n/m2<=6500 else None
def clear(t,m2):
    for p in _P:
        for m in p.finditer(t or ''):
            a=m.group(0); mid=a.replace(m.group(1),'')
            if LOW.search(a) or ASK.search(mid) or LOW.search(t[max(0,m.start()-12):m.start()]): continue
            v=value(m.group(1),m2,t[m.end(1):m.end(1)+30])
            if v: return v
