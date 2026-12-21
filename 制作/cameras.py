"""单一连续主线。从 controls.py 调整轨迹，旧镜位的控制点保存在 camera_ref。"""
import sys   # 兼容已有检查脚本取命令行版本名
from skyway import *
if __name__=='__main__':
    print('一台摄影机',len(Shots),'个定位点',TOTAL,'帧',TOTAL/FPS,'秒')
    for s in Shots:print(s.id,s.title,s.start+1,s.end)
