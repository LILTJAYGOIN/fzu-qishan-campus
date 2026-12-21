// EXT_meshopt_compression → 逐 bufferView 原始字节。仅作离线导入，可编辑场景无需此库。
import fs from 'node:fs'
import path from 'node:path'
import {MeshoptDecoder} from '../.deps/tools/node_modules/meshoptimizer/meshopt_decoder.mjs'
import {createRequire} from 'node:module'
const root=path.resolve('.deps/tools')
const basisDir=path.join(root,'node_modules/three/examples/jsm/libs/basis')
const cjs=path.join(root,'basis_transcoder.cjs')
if(!fs.existsSync(cjs))fs.copyFileSync(path.join(basisDir,'basis_transcoder.js'),cjs)
const basis=await createRequire(import.meta.url)(cjs)({wasmBinary:fs.readFileSync(path.join(basisDir,'basis_transcoder.wasm'))})
basis.initializeBasis()
await MeshoptDecoder.ready
for (const file of process.argv.slice(2)){
  const data = fs.readFileSync(file)
  const len = data.readUInt32LE(12)
  const doc = JSON.parse(data.toString('utf8',20,20+len))
  const bytes = data.subarray(28+len)
  const vectors=[]
  for(const view of doc.bufferViews){
    const ext=view.extensions?.EXT_meshopt_compression
    const loc=view.byteOffset??0
    if(!ext){
      if(view.buffer!==0)throw new Error('Missing meshopt compression')
      vectors.push(bytes.subarray(loc,loc+view.byteLength))
      continue
    }
    const start=ext.byteOffset??0
    const packed=bytes.subarray(start,start+ext.byteLength)
    const decoded=new Uint8Array(ext.count*ext.byteStride)
    MeshoptDecoder.decodeGltfBuffer(decoded,ext.count,ext.byteStride,packed,ext.mode,ext.filter??'NONE')
    if(view.byteLength!==decoded.byteLength)throw new Error('Unexpected length')
    vectors.push(decoded)
  }
  const slots=new Set(doc.materials.map(m=>m.pbrMetallicRoughness?.baseColorTexture?.index).filter(x=>x!==undefined))
  for(const idx of slots){
    const i=doc.textures[idx].extensions.KHR_texture_basisu.source
    const tex=new basis.KTX2File(vectors[doc.images[i].bufferView])
    if(!tex.isValid() || !tex.startTranscoding())throw new Error(file+' KTX2')
    const out=Buffer.alloc(8+tex.getImageTranscodedSizeInBytes(0,0,0,13))
    out.writeUInt32LE(tex.getWidth(),0)
    out.writeUInt32LE(tex.getHeight(),4)
    const valid=tex.transcodeImage(new Uint8Array(out.buffer,out.byteOffset+8,out.byteLength-8),0,0,0,13,0,-1,-1)
    if(!valid)throw new Error(file+' RGBA32')
    fs.writeFileSync(path.join("工作台","un-"+path.basename(file)+'.'+idx+'.rgba'),out)
    tex.close()
    tex.delete()
  }
  fs.writeFileSync(path.join("工作台","un-"+path.basename(file)+'.bin'), Buffer.concat(vectors))
}

