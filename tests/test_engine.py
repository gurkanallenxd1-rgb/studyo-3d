import copy,json,unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));from studyo3d.produce import validate,SIZE
S=json.loads((Path(__file__).resolve().parents[1]/'examples/friends.json').read_text())
class Test(unittest.TestCase):
 def test_valid(self):self.assertEqual(validate(S)['duration'],30)
 def test_bad_duration(self):
  s=copy.deepcopy(S);s['duration']=15
  with self.assertRaises(ValueError):validate(s)
 def test_invalid_scene(self):
  s=copy.deepcopy(S);s['scenes'][0]['location']='../../evil'
  with self.assertRaises(ValueError):validate(s)
 def test_overlap(self):
  s=copy.deepcopy(S);s['scenes'][0]['dialogue'][1]['start']=2
  with self.assertRaises(ValueError):validate(s)
 def test_resolution(self):self.assertEqual(SIZE['9:16'][1080],(1080,1920))
if __name__=='__main__':unittest.main()

class AudioPlacementTest(unittest.TestCase):
 def test_speech_position(self):
  import shutil,os,tempfile,wave,array
  from studyo3d.produce import audio
  if not shutil.which(os.environ.get('STUDYO_TTS','espeak-ng')) or not shutil.which('ffmpeg'):self.skipTest('TTS/FFmpeg unavailable')
  with tempfile.TemporaryDirectory() as d:
   out=Path(d);audio(S,out)
   for i,sc in enumerate(S['scenes']):
    for speaker in (0,1):
     with wave.open(str(out/'audio'/f'{i}_{speaker}.wav')) as w:
      rate=w.getframerate();samples=array.array('h',w.readframes(w.getnframes()))
      self.assertEqual(len(samples),sc['duration']*rate)
      for line in sc['dialogue']:
       a=round(line['start']*rate);b=round(line['end']*rate)
       if line['speaker']==speaker:self.assertTrue(any(samples[a:b]))
       else:self.assertFalse(any(samples[a:b]))
   with wave.open(str(out/'voice.wav')) as w:self.assertEqual(w.getnframes(),S['duration']*w.getframerate())
