"""取已有 720 预演的前段复看宽银幕取舍。只作运动和空间参考。"""
from 宽幅 import *
import 映色,subprocess,conform as c
def build(tag,startframe=0,endframe=T0+1):
    first=int(startframe);last=int(endframe)
    assert 0<=first<last<=T0+1
    install();映色.install()
    source=ROOT/'验收/航线/全航线_试听_AV11.mp4'
    d=Q/tag;d.mkdir(parents=True,exist_ok=False)
    scan=d/'前段构图.mp4'
    output=d/'宽幅前段.mp4'
    start=['ffmpeg','-nostdin','-loglevel','error','-xerror','-threads','3','-filter_threads','2']
    rd=start+['-ss',str(first/24),'-i',str(source),'-frames:v',str(last-first),'-an','-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc','-pix_fmt','rgb24','-f','rawvideo','-']
    wr=start+['-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-framerate','24','-i','-',
      '-vf','scale=out_color_matrix=bt709:out_range=tv:in_range=pc,format=yuv420p',
      '-c:v','libx264','-crf','16','-threads','5','-preset','veryfast','-g','48','-colorspace','bt709','-color_range','tv',
      '-video_track_timescale','24000','-movie_timescale','24000','-movflags','+faststart','-an','-n',str(scan)]
    r=subprocess.Popen(rd,stdout=subprocess.PIPE);w=subprocess.Popen(wr,stdin=subprocess.PIPE)
    try:
        for i in range(first,last):
            a=np.frombuffer(r.stdout.read(1280*720*3),np.uint8).reshape(720,1280,3)
            top=float(Y[i])*2/3
            v=np.zeros((720,1280,3),'u1')
            v[92:-92]=fl.grade(np.asarray(Image.fromarray(a).resize((1280,536),Image.Resampling.LANCZOS,box=(0,top,1280,min(720,top+536)))))
            if 22<=i<=156:
                im=Image.fromarray(v)
                for _,t,(x,y,art)in fl.schedules(3)[:2]:
                    sig=art.resize((420,127),Image.Resampling.LANCZOS)
                    im.paste(sig,(round(x*2/3),round(y*2/3)),sig.getchannel('A').point(lambda p:p*fl.env(i,t)))
                v=np.asarray(im)
            w.stdin.write(v.data)
            if i%550==0:print(i,flush=True)
    finally:
        r.stdout.close();w.stdin.close()
    assert r.wait()==w.wait()==0
    c.mux(ROOT/'剪辑/声音/F1B',scan,output,str(first),str(last-first),'循弧入湖 · 前段宽银幕构图参考','256k')
if __name__=='__main__':build(*sys.argv[1:])
