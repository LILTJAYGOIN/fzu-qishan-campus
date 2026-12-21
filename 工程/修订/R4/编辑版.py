"""从新增接路和修订建筑的网格导出完整 Blender 编辑副本。"""
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'制作'))
import import_blend
src=ROOT/'工程/qishan_R4.zip'
data=json.loads((ROOT/'核验/修订/R4/园路核对.json').read_bytes())
with src.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==data['新网格']
dst=ROOT/'工程/循弧入湖_工作版_AV11_R4.blend'
assert not dst.exists() and not any((ROOT/'核验/工程'/(dst.stem+end+'.json')).exists()for end in ('-生成','-重开'))
import_blend.main(dst,set(),src.stem)
