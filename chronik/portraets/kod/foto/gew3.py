import sys,numpy as np; sys.path[:0]=['/dev/shm/pt/onnx','/dev/shm/pt/lib26']; import onnx,torch; from onnx import numpy_helper as h
m=onnx.load('/tmp/claude-0/s/732440802147/scratchpad/ana/sr/real_esrgan_x2.onnx'); W={i.name:torch.from_numpy(h.to_array(i).astype('f4').copy()) for i in m.graph.initializer if '::' not in i.name}; print(len(W),list(W)[:3],W['conv_first.weight'].shape if 'conv_first.weight' in W else ''); torch.save(W,'/dev/shm/mod2/x2.pt')
from collections import Counter; print(Counter(n.op_type for n in m.graph.node)); print([n.op_type for n in m.graph.node][:12])
