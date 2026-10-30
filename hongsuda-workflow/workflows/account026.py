from pathlib import Path
import os,shutil,asyncio,subprocess,json,re,math,hashlib,wave,time,sys,concurrent.futures
import numpy as np
import edge_tts
from PIL import ImageFont,Image,ImageDraw
PROJECT_ROOT=Path(__file__).resolve().parents[1];ROOT=PROJECT_ROOT;T=Path(os.environ.get('HSD_WORKDIR',str(ROOT/'runtime/account026')));D=ROOT/'output';SRC=ROOT/'examples/account026/copy'
FONT=Path(os.environ.get('HSD_FONT',r'C:\Windows\Fonts\Noto Sans SC Bold (TrueType).otf'));FONT=FONT if FONT.exists() else Path(r'C:\Windows\Fonts\msyhbd.ttc');T.mkdir(parents=True,exist_ok=True);D.mkdir(parents=True,exist_ok=True);(T/'fonts').mkdir(exist_ok=True);shutil.copy2(FONT,T/'fonts'/FONT.name)
LOGO=ROOT/'assets/鸿速达_LOGO.png'
CFG=[
 {'id':'01','country':'荷兰','route':'广东E特快','product':'家居用品','film':'浪浪山小妖怪','film_url':'https://www.bilibili.com/video/BV1XV87zaEzu/','music':'Sun and His Daughter','author':'Eugenio Mininni','music_id':580,'music_file':'music-01.mp3','voice':'zh-CN-YunxiNeural','rate':'+2%','pitch':'+22Hz','shift':1.12,'color':'#ffc46b','hook':'这一队小妖，出发的阵仗是摆出来了。可路怎么走，还得先把规则弄清楚。','hook_head':['一队人出发','先把路线弄清楚'],'brand':'货物出国也一样。鸿速达国际物流，先核货物属性，再确认目的地和渠道。今天说荷兰的广东E特快。'},
 {'id':'02','country':'巴西','route':'上海EMS','product':'背包','film':'疯狂动物城2','film_url':'https://www.bilibili.com/video/BV1Mfy6B3EzT/','music':'Deep Urban','author':'Eugenio Mininni','music_id':623,'music_file':'music-02-long.mp3','voice':'zh-CN-YunjianNeural','rate':'+7%','pitch':'-5Hz','shift':.98,'color':'#70e0ce','hook':'朱迪和尼克追线索，细节总得一项项对上。寄件申报也是，名字写得含糊，后面的核验就难。','hook_head':['追线索看细节','寄件申报也一样'],'brand':'鸿速达国际物流，提供国际寄运服务。背包寄往巴西，先把实物属性和申报资料核对好，再确认上海EMS的交寄要求。'},
 {'id':'03','country':'新西兰','route':'广州EUB','product':'书籍','film':'罗小黑战记2','film_url':'https://www.bilibili.com/video/BV1xTGtzvEWA/','music':'Discover','author':'Eugenio Mininni','music_id':587,'music_file':'music-03.mp3','voice':'zh-CN-XiaoyiNeural','rate':'+8%','pitch':'+12Hz','shift':1.04,'color':'#8ed4ff','hook':'别看小黑个头小，一出门，也有自己的冒险。小件寄往新西兰，出发前要看的，是重量、尺寸和渠道规则。','hook_head':['小件要出发','先过重量尺寸关'],'brand':'鸿速达国际物流，帮你核对国际寄运的适用渠道。这一条说书籍寄往新西兰，按广州EUB邮政小包的条件预审。'},
 {'id':'04','country':'比利时','route':'广州EUB','product':'背包','film':'头脑特工队2','film_url':'https://www.bilibili.com/video/BV1wZ421Y7u9/','music':'Night Sky Hip Hop','author':'Michael Ramir C.','music_id':970,'music_file':'music-04-long.mp3','voice':'zh-CN-XiaoxiaoNeural','rate':'+4%','pitch':'-2Hz','shift':.97,'color':'#e9add4','hook':'信息一多，脑子里的小人先忙起来了。可申报这件事，越着急，越要把产品写具体。','hook_head':['信息越多','申报越要写具体'],'brand':'鸿速达国际物流，做国际寄运，也先把资料核清楚。背包寄往比利时，这次按广州EUB邮政小包来核验。'},
 {'id':'05','country':'意大利','route':'广州EUB内电','product':'无线鼠标','film':'熊出没·重启未来','film_url':'https://www.bilibili.com/video/BV129ftY2EXc/','music':'Secret Garden','author':'Eugenio Mininni','music_id':595,'music_file':'music-05-long.mp3','voice':'zh-CN-YunyangNeural','rate':'+8%','pitch':'+10Hz','shift':1.025,'color':'#c2e888','hook':'未来世界的装备看着厉害，可寄东西时，带不带电、怎么装电池，还得先分清。无线鼠标，也不能只说一句有电就能走。','hook_head':['带电怎么寄','先把电池分清楚'],'brand':'鸿速达国际物流，按产品属性核对国际寄运渠道。无线鼠标寄往意大利，要先核产品和电池参数，再看广州EUB内电渠道。'}]
def run(args,**kw):return subprocess.run(args,check=True,capture_output=True,**kw)
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,width,height','-of','json',str(p)]))
def dur(p):return float(probe(p)['format']['duration'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def spoken(s):
 s=s.replace('kg','公斤').replace('cm','厘米').replace('500g','500克').replace('50g','50克').replace('1.5m','1.5米').replace('3m','3米').replace('×','乘').replace('÷','除以').replace('/票','每票')
 return s.strip('；。 ，')+'。'
def splitbody(s):
 chunks=[]
 for part in re.split(r'[；。]',s):
  part=part.strip()
  if not part:continue
  while len(part)>62:
   candidates=[m.end() for m in re.finditer('，',part[:60]) if m.end()>22]
   cut=candidates[-1] if candidates else 56;chunks.append(part[:cut].strip('，'));part=part[cut:]
  if part:chunks.append(part)
 return chunks
def headlines(c,label,txt):
 i=c['id'];ct=c['country'];rt=c['route']
 if label=='渠道说明':return [f'寄往{ct}',rt]
 if label=='可走货物':
  if i=='05' and ('不能' in txt or '纯电池' in txt):return ['内电不等于纯电池','别把敏感货混为一谈']
  if '不接' in txt or '不收' in txt:return ['先看收寄范围','特殊属性要核清']
  return [c['product']+'先预审','按实物属性核验']
 if '2.99' in txt:return ['2.99kg内免泡','3kg起另核免泡条件']
 if '6000' in txt:return ['触发计泡时','体积重与实重取大']
 if '40cm' in txt:return ['3kg起','核验40cm免泡条件'] if i=='01' else ['单边达到40cm','核验体积重计费']
 if label=='重量尺寸':return ['单件限重'+('30kg' if i in ['01','02'] else '2kg'), '外箱尺寸也要核对']
 if '50g' in txt:return ['不足50g按50g计费','新西兰指定路向口径'] if i=='03' else ['首重和续重','计费单位均为50g']
 if '4元' in txt:return ['折扣运费之外','另加4元/票报关费']
 if '30元' in txt or ('挂号费' in txt and i=='05'):return ['挂号费30元/票','挂号费不打折']
 if '不承诺包税' in txt or '税费' in txt:return ['税费与清关另核','不承诺包税'] if i not in ['01','02'] else ['运费之外','税费和服务边界另核']
 if label=='计费与税费':return ['按对应渠道核价','费用分项算清楚']
 if '参考时效' in txt:return ['按实际节点核实时效','不作固定到达承诺']
 if label=='派送与售后':
  if i=='05' and ('开查' in txt or '签收' in txt):return ['无签收信息','上网后不支持开查赔偿']
  if i in ['03','04'] and ('证明' in txt or '补偿' in txt):return ['无签收妥投证明','相关服务边界寄前确认']
  if '海关' in txt or '赔付' in txt:return ['海关查验无理赔','其他异常协助开查']
  return ['衔接目的地邮政','地址和投递范围另核']
 if '模糊' in txt or '申报' in txt:return ['申报写具体产品','资料与实物一致']
 return ['封箱后再核对','重量・尺寸・完整地址']
def scenes(c):
 p=next(SRC.glob(f'账号026_{c["id"]}_*.txt'));original=p.read_text(encoding='utf8');c['source_name']=p.name;c['original']=original
 arr=[{'text':c['hook'],'head':c['hook_head'],'fact':''},{'text':c['brand'],'head':['鸿速达国际物流','先核货，再选渠道'],'fact':c['country']+' / '+c['route']}]
 for p in original.split('\n\n')[1:]:
  p=p.strip()
  if not p or p.startswith('#'):continue
  if '：' in p:label,body=p.split('：',1)
  else:label,body='渠道说明',p
  for chunk in splitbody(body):arr.append({'text':spoken(chunk),'head':headlines(c,label,chunk),'fact':chunk,'section':label})
 arr.append({'text':f'鸿速达国际物流。先把{c["product"]}的资料核清楚，再确认{c["country"]}这票货怎么走。','head':['鸿速达国际物流','资料核清楚，再安排寄运'],'fact':c['country']+' / '+c['route']})
 return arr
async def voiceone(c,sem):
 ident=c['id'];folder=T/('v'+ident);folder.mkdir(exist_ok=True);rows=scenes(c);at=.25
 for n,row in enumerate(rows):
  raw=folder/f'raw-{n:02d}.mp3';out=folder/f'vo-{n:02d}.wav';tim=folder/f'time-{n:02d}.json'
  if not raw.exists() or not tim.exists():
   for attempt in range(3):
    try:
     async with sem:
      words=[];service=edge_tts.Communicate(row['text'],c['voice'],rate=c['rate'],pitch=c['pitch'],boundary='WordBoundary')
      with raw.open('wb') as f:
       async for x in service.stream():
        if x['type']=='audio':f.write(x['data'])
        elif x['type']=='WordBoundary':words.append({'text':x['text'],'start':x['offset']/1e7,'end':(x['offset']+x['duration'])/1e7})
      tim.write_text(json.dumps(words,ensure_ascii=False),encoding='utf8')
     break
    except Exception:
     if attempt==2:raise
     await asyncio.sleep(2)
  if not out.exists():
   fx=f'rubberband=pitch={c["shift"]}:formant=shifted,equalizer=f={950+int(ident)*120}:t=q:w=1.1:g={1+int(ident)*.3},loudnorm=I=-18:TP=-2.5:LRA=8'
   await asyncio.to_thread(run,['ffmpeg','-v','error','-i',str(raw),'-af',fx,'-ar','48000','-ac','1','-y',str(out)])
  d=dur(out);row.update({'at':round(at,3),'duration':d,'file':str(out),'words':json.loads(tim.read_text(encoding='utf8'))});at+=math.ceil((d+.32)*30)/30
 total=math.ceil(at+1);c['rows']=rows;c['total']=total
 (folder/'plan.json').write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf8');print('VOICE READY',ident,total,'s',len(rows),'sections',flush=True)
 return c
def writewav(p,a,sr=48000):
 with wave.open(str(p),'wb') as f:f.setnchannels(a.shape[1] if a.ndim>1 else 1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
def audiomix(c):
 folder=T/('v'+c['id']);sr=48000;N=sr*c['total'];vo=np.zeros((N,2),dtype=np.float32)
 for r in c['rows']:
  with wave.open(r['file'],'rb') as f:y=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float32)/32768
  start=round(r['at']*sr);end=min(N,start+len(y));vo[start:end]+=y[:end-start,None]*.9
 music=T/c['music_file'];sd=dur(music);tempo=min(1,(sd-.2)/(c['total']+.1))
 decoded=folder/'music-decoded.wav';run(['ffmpeg','-v','error','-i',str(music),'-af',f'atempo={tempo},loudnorm=I=-20:TP=-3:LRA=10','-t',str(c['total']),'-ar','48000','-ac','2','-y',str(decoded)])
 with wave.open(str(decoded),'rb') as f:y=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float32).reshape(-1,2)/32768
 bg=np.zeros((N,2),dtype=np.float32);bg[:min(N,len(y))]=y[:N];t=np.arange(N)/sr;env=np.full(N,.58,dtype=np.float32)
 for r in c['rows']:
  a=r['at'];b=a+r['duration'];duck=np.clip((t-(a-.12))/.12,0,1)*np.clip(((b+.18)-t)/.18,0,1);env*=1-.56*duck
 env*=np.clip(t/.4,0,1)*np.clip((c['total']-t)/1.25,0,1);bg*=env[:,None];mix=vo+bg
 # Unique sound design for each film, no shared stock effects.
 rng=np.random.default_rng(90260+int(c['id']));k=int(.22*sr);u=np.arange(k)/sr;hit=(rng.normal(size=k)*np.exp(-u*42)*.012+np.sin(2*np.pi*(48+int(c['id'])*9)*u)*np.exp(-u*23)*.045)
 mix[:k]+=hit[:,None]
 peak=float(np.max(np.abs(mix)));mix*=min(1,.84/max(peak,.001));p=folder/'mix.wav';writewav(p,mix);c['voice_fingerprint']=hashlib.sha256(vo.tobytes()).hexdigest();return p
def asscolor(hex):return '&H00'+hex[5:7]+hex[3:5]+hex[1:3]
def assstamp(t):
 n=round(t*100);return f'{n//360000}:{n//6000%60:02d}:{n//100%60:02d}.{n%100:02d}'
def esc(s):return s.replace('\\','／').replace('{','（').replace('}','）').replace('\n',r'\N')
def wrap(s,size=38,width=910):
 font=ImageFont.truetype(str(FONT),size);lines=[];line=''
 for x in s:
  if font.getlength(line+x)>width and line:lines.append(line);line=x
  else:line+=x
 if line:lines.append(line)
 return lines
def subtitle(c):
 folder=T/('v'+c['id']);accent=asscolor(c['color'])
 styles='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Brand,Noto Sans SC,36,&H00FFFFFF,&H00FFFFFF,&H90000000,&H00000000,-1,0,0,0,100,100,1,0,1,0,0,7,0,0,0,1
Style: Head,Noto Sans SC,76,&H00FFFFFF,&H00FFFFFF,&H90000000,&H00000000,-1,0,0,0,100,100,0,0,1,2.5,1,7,0,0,0,1
Style: Fact,Noto Sans SC,36,&H00FFFFFF,&H00FFFFFF,&H80000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Caption,Noto Sans SC,64,&H00FFFFFF,&H00FFFFFF,&H00101A22,&H80000000,-1,0,0,0,100,100,0,0,1,4,1.5,2,65,65,170,1
Style: Foot,Noto Sans SC,20,&H009DA9B2,&H00FFFFFF,&H80000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
 events=[]
 def event(a,b,style,text,layer=2):events.append(f'Dialogue: {layer},{assstamp(a)},{assstamp(b)},{style},,0,0,0,,{text}')
 event(0,c['total'],'Brand',r'{\pos(145,42)}'+esc('鸿速达国际物流'))
 for i,r in enumerate(c['rows']):
  a=max(0,r['at']-.12);b=c['rows'][i+1]['at']-.12 if i+1<len(c['rows']) else c['total']
  h=r['head'];size=76
  while max(ImageFont.truetype(str(FONT),size).getlength(x) for x in h)>950:size-=2
  event(a,b,'Head',r'{\move(54,125,54,105,0,160)\fs'+str(size)+'}'+esc(h[0])+r'\N{\c'+accent+'}'+esc(h[1]))
  if r['fact']:
   lines=wrap(r['fact'],size=36,width=940);height=max(72,46*len(lines)+24)
   event(a,b,'Fact',r'{\pos(38,1440)\p1\bord0\shad0\c&H162330&\alpha&H35&}'+f'm 0 0 l 1004 0 l 1004 {height} l 0 {height}'+r'{\p0}',1)
   event(a,b,'Fact',r'{\pos(64,1452)}'+esc('\n'.join(lines)))
  tokens=r['words'];group=[];chars=0;groups=[]
  for w in tokens:
   if chars+len(w['text'])>26 and group:groups.append(group);group=[];chars=0
   group.append(w);chars+=len(w['text'])
  if group:groups.append(group)
  for g in groups:
   st=r['at']+g[0]['start'];en=min(r['at']+r['duration'],r['at']+g[-1]['end']+.12)
   event(st,en,'Caption',esc('\n'.join(wrap(''.join(w['text'] for w in g),size=64,width=930))))
 p=folder/'subtitles.ass';p.write_text(styles+'\n'.join(events)+'\n',encoding='utf-8-sig');return p
def movie_filter(c):
 ranges={'01':[(3,14),(20,32),(36,49),(56,91)],'02':[(3,14),(19,42),(60,65),(70,82),(96,127)],'03':[(3,31),(36,52),(63,79),(85,91)],'04':[(3,82),(87,126)],'05':[(9,44),(48,56.5),(59,91)]}[c['id']]
 speed=sum(b-a for a,b in ranges)/c['total'];c['movie_speed']=speed
 cuts=';'.join(f'[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[s{n}]' for n,(a,b) in enumerate(ranges))
 join=''.join(f'[s{n}]' for n in range(len(ranges)))+f'concat=n={len(ranges)}:v=1:a=0,setpts=PTS/{speed:.10f}'
 focus={'01':'if(between(t,52,63),950,655)','02':'if(between(t,38,49)+between(t,105,116),950,655)','04':'if(between(t,66,73),350,655)'}.get(c['id'],'655')
 return cuts+';'+join+f",fps=30,crop=610:630:x='{focus}':y=170,split=2[fg][bg];[bg]scale=90:160:force_original_aspect_ratio=increase,crop=90:160,boxblur=5:2,scale=1080:1920,eq=brightness=-0.14:saturation=0.52[canvas];[fg]scale=1080:1112[front];[canvas][front]overlay=0:300[composed];[2:v]crop=628:628:59:74,scale=72:72,format=rgba[mark];[composed][mark]overlay=54:26:repeatlast=1,ass=v{c['id']}/subtitles.ass:fontsdir=fonts,format=nv12[v]"

def render(c,preview=False):
 folder=T/('v'+c['id']);mix=audiomix(c);subtitle(c);graph=movie_filter(c);(folder/'filter.txt').write_text(graph,encoding='utf8')
 out=D/f'账号026_{c["id"]}_{c["country"]}_{c["route"]}_剧情解说.mp4' 
 comment={'source_copy':c['source_name'],'original_copy':c['original'],'film':c['film'],'film_source':c['film_url'],'music':c['music'],'music_author':c['author'],'music_source':f'https://assets.mixkit.co/music/{c["music_id"]}/{c["music_id"]}.mp3','music_license':'https://mixkit.co/license/#musicFree','voice':c['voice'],'rate':c['rate'],'pitch':c['pitch'],'pitch_shift':c['shift'],'review_status':'内部审片；影视素材商业授权未核实；不表示IP合作','movie_repeats':False,'batch_unique_media':True,'branding':'鸿速达LOGO与鸿速达国际物流公司名组合展示','logo_source':str(LOGO)}
 if preview:
  args=['ffmpeg','-v','error','-filter_complex_threads','2','-ss','0','-i',str(T/f'film-{c["id"]}.mp4'),'-i',str(mix),'-i',str(LOGO),'-filter_complex',graph,'-map','[v]','-ss','5','-frames:v','1','-y',str(folder/'preview.jpg')]
  run(args,cwd=str(T));return
 args=['ffmpeg','-hide_banner','-loglevel','warning','-filter_complex_threads','2','-threads','2','-i',str(T/f'film-{c["id"]}.mp4'),'-i',str(mix),'-i',str(LOGO),'-filter_complex',graph,'-map','[v]','-map','1:a','-t',str(c['total']),*(['-c:v','libx264','-preset','fast','-crf','20'] if os.environ.get('HSD_VIDEO_ENCODER')=='libx264' else ['-c:v','h264_qsv','-preset','fast','-global_quality','23','-look_ahead','0']),'-af','volume=0.75','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title='+c['country']+' '+c['route']+' 鸿速达剧情解说','-metadata','comment='+json.dumps(comment,ensure_ascii=False,separators=(',',':')),'-progress',str(folder/'render.progress'),'-y',str(out)]
 log=folder/'render.log'
 with log.open('wb') as f:
  p=subprocess.run(args,cwd=str(T),stdout=f,stderr=f)
 if p.returncode:raise RuntimeError(c['id']+' render failed: '+log.read_text(encoding='utf8',errors='replace')[-2500:])
 c['output']=str(out);print('RENDER READY',c['id'],c['total'],'s',out.stat().st_size,flush=True)
 return c
async def prepare():
 sem=asyncio.Semaphore(2);return await asyncio.gather(*(voiceone(c,sem) for c in CFG))
def main():
 mode=sys.argv[1] if len(sys.argv)>1 else 'prepare'
 if mode=='prepare':
  configs=asyncio.run(prepare());(T/'batch-plan.json').write_text(json.dumps(configs,ensure_ascii=False,indent=2),encoding='utf8')
 elif mode=='preview':
  configs=json.loads((T/'batch-plan.json').read_text(encoding='utf8'))
  for c in configs:render(c,True)
 elif mode=='render':
  configs=json.loads((T/'batch-plan.json').read_text(encoding='utf8'))
  with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
   result=list(pool.map(render,configs))
  (T/'batch-rendered.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()
