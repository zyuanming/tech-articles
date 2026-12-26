from pathlib import Path
import json
import numpy as np
import sklearn
from sklearn.feature_extraction.text import CountVectorizer,TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
ROOT=Path(__file__).resolve().parent
docs=['图层 渲染 图层 渲染 渲染 缓存','图层 错位 布局','图层 渲染 色彩','图层 渲染 模糊','图层 渲染 纹理']
query='渲染 错位'
options=dict(tokenizer=str.split,token_pattern=None)
counts=CountVectorizer(**options)
c=counts.fit_transform(docs).toarray()
terms=counts.get_feature_names_out()
tfs=TfidfVectorizer(use_idf=False,**options)
x0=tfs.fit_transform(docs)
q0=tfs.transform([query])
tfidf=TfidfVectorizer(use_idf=True,smooth_idf=True,sublinear_tf=False,**options)
x=tfidf.fit_transform(docs)
q=tfidf.transform([query])
idf=tfidf.idf_
df=(c>0).sum(axis=0)
assert np.array_equal(terms,tfidf.get_feature_names_out())
assert np.allclose(idf,1+np.log((1+len(docs))/(1+df)))
assert np.allclose(x.toarray(),(c*idf)/np.linalg.norm(c*idf,axis=1,keepdims=True))
score0=cosine_similarity(q0,x0)[0]
score=cosine_similarity(q,x)[0]
assert np.argmax(score0)==0 and np.argmax(score)==1
qraw=counts.transform([query]).toarray()[0]*idf
raw=c*idf
dots=(raw*qraw).sum(axis=1)
assert np.allclose(dots/(np.linalg.norm(raw,axis=1)*np.linalg.norm(qraw)),score)
controls={}
for s in ['偏移','渲染 偏移','错位','缓存']:
 z=tfidf.transform([s]);controls[s]={'vector':z.toarray()[0].tolist(),'scores':cosine_similarity(z,x)[0].tolist(),'nnz':int(z.nnz)}
assert controls['偏移']['nnz']==0
data=dict(sklearn_version=sklearn.__version__,numpy_version=np.__version__,docs=docs,query=query,terms=terms.tolist(),count=c.tolist(),df=df.tolist(),idf=idf.tolist(),raw=raw.tolist(),qraw=qraw.tolist(),raw_dots=dots.tolist(),norms=np.linalg.norm(raw,axis=1).tolist(),qnorm=float(np.linalg.norm(qraw)),tf_scores=score0.tolist(),tfidf_scores=score.tolist(),normalized=x.toarray().tolist(),qnormalized=q.toarray()[0].tolist(),controls=controls)
(ROOT/'measurements.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:data[k] for k in ['tf_scores','tfidf_scores','idf','raw_dots','norms','qnorm','controls']},ensure_ascii=False))
