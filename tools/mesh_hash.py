"""按文件名和内容计算网格包摘要，忽略 ZIP 时间、顺序与压缩器差异。"""
import hashlib
import zipfile


def mesh_digest(path):
    result = hashlib.sha256()
    with zipfile.ZipFile(path) as file:
        names = sorted(file.namelist())
        if len(set(names)) != len(names):
            raise ValueError(f"{path} 存在重名条目")
        for name in names:
            with file.open(name) as f:
                digest = hashlib.file_digest(f, "sha256").digest()
            result.update(name.encode("utf-8") + b"\0" + digest)
    return {"members": len(names), "content_sha256": result.hexdigest()}
