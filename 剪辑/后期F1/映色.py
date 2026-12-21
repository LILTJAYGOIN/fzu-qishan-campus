"""统一雨后傍晚显示曲线。按 8 位 RGB 全范围显示值，以单调三次插值生成 256 级 LUT。"""
import finishlook as fl
import numpy as np
CURVE={"in8":[0,12,22,36,60,90,122,155,185,213,235,250,255],"R":[0,8,18,34,61,93,126,158,188,214,235,248,252],"G":[0,8,17,33,60,92,125,157,187,213,234,247,251],"B":[0,8,17,33,60,92,124,156,185,210,231,245,249]}
def install():
    table=fl.table(CURVE)
    assert table.shape==(256,1,3) and (np.diff(table[:,0].astype(int),axis=0)>=0).all()
    fl.CURVE=CURVE
    fl.LOOK=table
    return table

