import sys,json,subprocess,numpy as np,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
W,H=576,1024
raw=subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[1],'-vf',f'scale={W}:{H},fps=30','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
det=vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path='pose.task'),running_mode=vision.RunningMode.IMAGE,num_poses=4,min_pose_detection_confidence=0.15,min_tracking_confidence=0.2))
out=[]
for i,f in enumerate(fr):
    r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f)))
    found=list(zip(r.pose_landmarks,r.pose_world_landmarks))
    if len(found)<2 and found:  # hide the dancer already found and look again
        g=f.copy(); xs=[p.x for p in found[0][0]]; ys=[p.y for p in found[0][0]]
        x0,x1=np.percentile([x*W for x in xs],[5,95]); g[max(0,int(min(ys)*H)-60):H, max(0,int(x0)-15):int(x1)+15]=128
        r2=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(g)))
        found+=list(zip(r2.pose_landmarks,r2.pose_world_landmarks))[:1]
    people=[]
    for im,w in found[:2]:
        people.append(dict(img=[[p.x,p.y] for p in im],w=[[p.x,p.y,p.z] for p in w],bright=float(f[int(np.clip((im[11].y+im[23].y)/2,0,.99)*H),int(np.clip((im[11].x+im[12].x)/2,0,.99)*W),2])-float(f[int(np.clip((im[11].y+im[23].y)/2,0,.99)*H),int(np.clip((im[11].x+im[12].x)/2,0,.99)*W),0])))
    out.append(people)
json.dump(out,open('track.json','w'))
n=[len(p) for p in out]; print('frames',len(n),'with two',sum(x==2 for x in n[:660]),'of 660')
