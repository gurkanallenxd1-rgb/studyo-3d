"""Validated, bounded offline production stages. Audio engine is eSpeak NG + FFmpeg."""
import argparse, json, os, re, subprocess, sys, wave, math, shutil, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LOCATIONS={'street','home','school','hospital','cafe','office','market','bus_stop'}; ACTIONS={'walk','run','talk','sit','wave'}; EMOTIONS={'happy','sad','neutral'}
SIZE={'9:16':{360:(360,640),720:(720,1280),1080:(1080,1920)},'16:9':{360:(640,360),720:(1280,720),1080:(1920,1080)},'1:1':{360:(360,360),720:(720,720),1080:(1080,1080)}}
ROLES=['Ege','Defne','Selin','Ada','Mert','Arda','Deniz','Elif','Gürkan']
def run(*args, **kw):subprocess.run([str(x) for x in args],check=True,**kw)
def require(cond,msg):
 if not cond:raise ValueError(msg)
def validate(s):
 require(isinstance(s,dict),'Senaryo nesne olmalı');require(type(s.get('duration')) is int and s['duration'] in (15,30,60,90),'Süre geçersiz');require(s.get('format') in SIZE,'Format geçersiz');require(s.get('style') in ('clay','toon'),'Stil geçersiz')
 for key in ('title','topic'):require(isinstance(s.get(key),str) and 1<=len(s[key])<=300,f'{key} geçersiz')
 require(isinstance(s.get('characters'),list) and len(s['characters'])==2,'İki karakter gerekli')
 for c in s['characters']:
  require(isinstance(c.get('name'),str) and 1<=len(c['name'])<=40,'Karakter adı geçersiz')
  for key in ('skin','hair','shirt','pants'):require(re.fullmatch(r'#[0-9a-fA-F]{6}',c.get(key,'')),f'{key} geçersiz')
 require(isinstance(s.get('scenes'),list) and 3<=len(s['scenes'])<=12,'3–12 sahne gerekli');total=0
 for k,sc in enumerate(s['scenes']):
  require(sc.get('location') in LOCATIONS and sc.get('action') in ACTIONS and sc.get('emotion') in EMOTIONS,f'Sahne {k+1} geçersiz');d=sc.get('duration');require(type(d) is int and 4<=d<=30,'Sahne süresi geçersiz');total+=d
  require(isinstance(sc.get('dialogue'),list) and 1<=len(sc['dialogue'])<=6,'Diyalog sayısı geçersiz');end=0
  for line in sc['dialogue']:
   require(type(line.get('speaker')) is int and line['speaker'] in (0,1),'Konuşan geçersiz');start=line.get('start');stop=line.get('end');require(type(start) in (int,float) and type(stop) in (int,float) and math.isfinite(start) and math.isfinite(stop) and end<=start<stop<=d and stop-start>=.7,'Diyalog zamanları çakışıyor veya geçersiz');end=stop
   require(isinstance(line.get('text'),str) and 1<=len(line['text'])<=180 and not any(ord(c)<32 for c in line['text']),'Diyalog metni geçersiz')
 require(total==s['duration'],'Sahne süreleri toplamı yanlış');return s

def write_progress(out,step,role,detail):
 record={'step':step,'role':role,'detail':detail,'time':time.time()};print(json.dumps(record,ensure_ascii=False),flush=True)
 with (out/'progress.jsonl').open('a') as f:f.write(json.dumps(record,ensure_ascii=False)+'\n')

def wavlen(path):
 with wave.open(str(path)) as f:return f.getnframes()/f.getframerate()
def stamp(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def tempo(r):
 parts=[]
 while r>2:parts.append('atempo=2');r/=2
 while r<.5:parts.append('atempo=0.5');r*=2
 parts.append(f'atempo={r:.6f}');return ','.join(parts)
def audio(s,out):
 from array import array
 tracks=out/'audio';tracks.mkdir(exist_ok=True);subs=[];offset=0;rate=48000;whole=array('h')
 def write(path,samples):
  with wave.open(str(path),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(samples.tobytes())
 for i,sc in enumerate(s['scenes']):
  length=sc['duration']*rate;speakers=[array('h',[0])*length,array('h',[0])*length]
  for j,line in enumerate(sc['dialogue']):
   raw=tracks/f'raw_{i}_{j}.wav';dest=tracks/f'line_{i}_{j}.wav';slot=line['end']-line['start'];voice=['tr+m3','tr+m1'][line['speaker']]
   run(os.environ.get('STUDYO_TTS','espeak-ng'),'-v',voice,'-s','155','-w',raw,'--',line['text']);t=wavlen(raw);require(t>0,'Boş TTS');speed=max(1,t/(slot-.12));require(speed<=2.5,'Diyalog süresine sığmıyor')
   run('ffmpeg','-v','error','-y','-i',raw,'-af',tempo(speed),'-ar',str(rate),'-ac','1','-c:a','pcm_s16le',dest)
   with wave.open(str(dest)) as w:data=array('h',w.readframes(w.getnframes()))
   start=round(line['start']*rate);stop=round(line['end']*rate);n=min(len(data),stop-start)
   require(n>0 and any(data[:n]),'TTS ses verisi boş')
   # Explicit sample placement avoids FFmpeg filter timestamp differences.
   for k in range(n):
    fade=min(1,(n-k)/max(1,rate*.04));speakers[line['speaker']][start+k]=int(data[k]*.78*fade)
   subs.append((offset+line['start'],offset+line['end'],s['characters'][line['speaker']]['name']+': '+line['text']))
  for j,data in enumerate(speakers):write(tracks/f'{i}_{j}.wav',data);require(wavlen(tracks/f'{i}_{j}.wav')==sc['duration'],'Ses uzunluğu yanlış')
  mix=array('h',(max(-32767,min(32767,a+b)) for a,b in zip(*speakers)));write(tracks/f'scene_{i}.wav',mix);whole.extend(mix);offset+=sc['duration']
 write(out/'voice.wav',whole);require(wavlen(out/'voice.wav')==s['duration'],'Ses toplam süre hatası')
 (out/'subtitles.srt').write_text(''.join(f'{j+1}\n{stamp(start)} --> {stamp(end)}\n{text}\n\n' for j,(start,end,text) in enumerate(subs)),encoding='utf-8')
 return tracks

def main():
 p=argparse.ArgumentParser();p.add_argument('--story',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--resolution',type=int,choices=(360,720,1080),default=360);p.add_argument('--fps',type=int,choices=(12,24),default=12);p.add_argument('--music',type=Path,required=True);p.add_argument('--audio-only',action='store_true');p.add_argument('--reuse-frames',action='store_true');args=p.parse_args();s=validate(json.loads(args.story.read_text()));out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
 (out/'story.json').write_text(json.dumps(s,ensure_ascii=False,indent=2));(out/'progress.jsonl').write_text('')
 write_progress(out,1,'Ege',s['topic']);write_progress(out,2,'Defne',f'{len(s["scenes"])} sahne doğrulandı');write_progress(out,3,'Selin',f'{s["duration"]} saniye, {args.resolution}p, {args.fps} fps üretim sırası')
 tracks=audio(s,out);write_progress(out,4,'Ada','Özgün karakter ve sahne modelleri listelendi; Türkçe sesler hazır')
 if args.audio_only:return
 w,h=SIZE[s['format']][args.resolution];frames=out/'frames';frames.mkdir(exist_ok=True)
 if not args.reuse_frames:
  write_progress(out,5,'Mert','Blender sahneleri render ediliyor');env={**os.environ,'EGL_PLATFORM':'surfaceless','LIBGL_ALWAYS_SOFTWARE':'1','GALLIUM_DRIVER':'llvmpipe'}
  run('blender','-b','-t','4','--python-exit-code','1','--python',ROOT/'studyo3d/render.py','--','--story',out/'story.json','--out',frames,'--width',w,'--height',h,'--fps',args.fps,'--audio-dir',tracks,env=env)
 clips=[]
 for i,sc in enumerate(s['scenes']):
  expected=round(sc['duration']*args.fps);require(len(list(frames.glob(f's{i}_*.png')))==expected,f'Sahne {i+1}: kare eksik');clip=out/f'scene_{i}.mp4';clips.append(clip)
  run('ffmpeg','-v','error','-y','-framerate',args.fps,'-i',frames/f's{i}_%04d.png','-vf','fps=24','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-an',clip)
 listing=out/'scenes.txt';listing.write_text(''.join(f"file '{p.resolve()}'\n" for p in clips));raw=out/'silent.mp4';run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',listing,'-c','copy',raw)
 # SRT is also embedded visually; no user text interpolated in a shell command.
 d=s['duration'];require(args.music.is_file(),'Özgün müzik dosyası yok');dest=out/'video.mp4';style='FontName=DejaVu Sans,FontSize=11,PrimaryColour=&H00FFFFFF,OutlineColour=&H0020212B,Outline=1.3,Shadow=0,Alignment=2,MarginV=24,MarginL=12,MarginR=12'
 run('ffmpeg','-v','error','-y','-i',raw,'-i',out/'voice.wav','-stream_loop','-1','-i',args.music.resolve(),'-filter_complex',f"[0:v]subtitles=subtitles.srt:force_style='{style}'[v];[1:a]volume=1.1[voice];[2:a]volume=0.32,atrim=duration={d},afade=t=out:st={d-1}:d=1[music];[voice][music]amix=inputs=2:normalize=0,alimiter=limit=0.85:level=disabled[a]",'-map','[v]','-map','[a]','-t',d,'-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',dest,cwd=out)
 write_progress(out,6,'Arda','MP4 oluşturuldu; yayın öncesi kontrol ediliyor');probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',dest]));vid=next(x for x in probe['streams'] if x['codec_type']=='video');aud=next(x for x in probe['streams'] if x['codec_type']=='audio');require((vid['width'],vid['height'])==(w,h) and vid['codec_name']=='h264' and aud['codec_name']=='aac' and abs(float(probe['format']['duration'])-d)<.15,'Video kalite kontrolü başarısız');run('ffmpeg','-v','error','-xerror','-i',dest,'-f','null','-');(out/'qa.json').write_text(json.dumps({'width':w,'height':h,'duration':float(probe['format']['duration']),'video':vid['codec_name'],'audio':aud['codec_name'],'frames':int(vid['nb_frames']),'bytes':dest.stat().st_size,'scenes':len(s['scenes']),'resolution':args.resolution,'passed':True},indent=2));write_progress(out,7,'Deniz','FFprobe + tam decode doğrulandı');run('ffmpeg','-v','error','-y','-ss','2','-i',dest,'-frames:v','1','-update','1',out/'cover.jpg')
 (out/'caption.txt').write_text(f'{s["title"]}\n\n{s["topic"]}\n#STUDYO #3DAnimasyon #Hikaye\n');write_progress(out,8,'Elif','Kapak, açıklama ve etiketler hazır');write_progress(out,9,'Gürkan','İnceleme için hazır; otomatik yayımlanmadı')
if __name__=='__main__':main()
