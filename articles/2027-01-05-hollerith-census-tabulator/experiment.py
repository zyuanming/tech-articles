from pathlib import Path
import json
P=Path(__file__).parent
# Fictional pedagogic records; NOT 1890 census data or historic card layout.
records=[('A','adult'),('B','child'),('A','child'),('A','adult'),('B','adult'),('B','child'),('A','adult')]
fields=['A','B','adult','child']
cards=[[int(v in row) for v in fields]for row in records]
marginal=[sum(c[i] for c in cards)for i in range(4)]
cross=[[sum(c[i] and c[j] for c in cards)for j in [2,3]]for i in [0,1]]
assert marginal==[4,3,4,3] and cross==[[3,1],[1,2]]
(P/'measurements.json').write_text(json.dumps(dict(identity='fictional educational model; no historic records',fields=fields,records=records,card_bits=cards,marginal=marginal,cross=cross),ensure_ascii=False,indent=2)+'\n')
