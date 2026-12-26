from pathlib import Path
from collections import Counter
import json,tokenizers
from tokenizers import Tokenizer,models,pre_tokenizers,decoders,trainers
P=Path(__file__).parent
# Only our hand-written synthetic corpus; no downloaded language model or private text.
def train(corpus,size,name):
 t=Tokenizer(models.BPE())
 t.pre_tokenizer=pre_tokenizers.ByteLevel(add_prefix_space=False)
 t.decoder=decoders.ByteLevel()
 t.train_from_iterator(corpus,trainer=trainers.BpeTrainer(vocab_size=size,min_frequency=1,initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),show_progress=False))
 t.save(str(P/(name+'.json')))
 return t
# GPT-2-style reversible byte-to-visible-codepoint map used by ByteLevel.
# Build locally and verify entire 256-byte alphabet matches the open-source tokenizer.
bs=list(range(ord('!'),ord('~')+1))+list(range(ord('¡'),ord('¬')+1))+list(range(ord('®'),ord('ÿ')+1));cs=bs[:]
n=0
for b in range(256):
 if b not in bs:bs.append(b);cs.append(256+n);n+=1
back={chr(c):b for b,c in zip(bs,cs)}
assert set(back)==set(pre_tokenizers.ByteLevel.alphabet())
def raw(tok):return bytes(back[c] for c in tok)
def show_bytes(raw):
 try:return raw.decode('utf8')
 except UnicodeDecodeError:return ' '.join(f'{b:02X}' for b in raw)
def encode(t,s):
 e=t.encode(s);decoded=t.decode(e.ids,skip_special_tokens=False);assert decoded==s
 return dict(text=s,bytes=list(s.encode()),ids=e.ids,tokens=e.tokens,pieces=[dict(bytes=list(raw(tok)),display=show_bytes(raw(tok)))for tok in e.tokens],decoded=decoded,count=len(e.ids))
def info(t):
 data=json.loads(t.to_str());return dict(vocab_size=t.get_vocab_size(),merges=data['model']['merges'])
toy_corpus=['cat']*4+['cats']*3+['cap']*2
english=['cat']*4+['cats']*3+['cap']*2+['rain']*7+['weather']*6+['sunny']*5+['cloud']*4
chinese=['上海天气']*12+['上海好']*9+['天气好']*8+['深圳天气']*7
toy=train(toy_corpus,260,'toy-tokenizer')
en=train(english,269,'english-tokenizer');zh=train(chinese,269,'chinese-tokenizer')
assert toy.get_vocab_size()==260 and en.get_vocab_size()==269 and zh.get_vocab_size()==269
states={w:list(w)for w in dict.fromkeys(toy_corpus)};freq=Counter(toy_corpus);trace=[]
for pair in info(toy)['merges']:
 left,right=pair;counts=Counter()
 for w,parts in states.items():
  for a,b in zip(parts,parts[1:]):counts[(a,b)]+=freq[w]
 assert counts[tuple(pair)]==max(counts.values())
 trace.append(dict(rule=pair,count=counts[tuple(pair)],before={w:parts[:] for w,parts in states.items()},pair_counts=[dict(pair=list(k),count=v)for k,v in sorted(counts.items())]))
 for w,parts in states.items():
  merged=[];i=0
  while i<len(parts):
   if i+1<len(parts) and parts[i:i+2]==pair:merged.append(left+right);i+=2
   else:merged.append(parts[i]);i+=1
  states[w]=merged
 trace[-1]['after']={w:parts[:] for w,parts in states.items()}
test='上海天气好';e=encode(en,test);c=encode(zh,test)
assert e['count']>c['count']
pretoken_controls={s:toy.pre_tokenizer.pre_tokenize_str(s)for s in ['cat!a','cat a']}
assert [v[0]for v in pretoken_controls['cat!a']]==['cat','!','a']
assert [v[0]for v in pretoken_controls['cat a']]==['cat','Ġa']
results=dict(version=tokenizers.__version__,pretoken_controls=pretoken_controls,toy=dict(corpus=dict(Counter(toy_corpus)),**info(toy),trace=trace,examples=[encode(toy,s)for s in ['cat','cats','cap','cata','café🐱']]),english=dict(corpus=dict(Counter(english)),**info(en),example=e),chinese=dict(corpus=dict(Counter(chinese)),**info(zh),example=c),heldout=[encode(en,s)for s in ['🐱','上海天气好','weather']]+[encode(zh,s)for s in ['🐱','weather']])
(P/'measurements.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
print('version',tokenizers.__version__,'toy merges',results['toy']['merges'])
for name,x in [('en',e),('zh',c)]:print(name,x['count'],x['pieces'],x['ids'])
print('examples',[(x['text'],x['count'],x['pieces'])for x in results['toy']['examples']])
