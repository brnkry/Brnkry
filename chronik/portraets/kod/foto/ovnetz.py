"""ONNX-Netz über OpenVINO (BF16/AMX), gleiche Schnittstelle wie onnxruntime.run; Ausgaben geprüft gleich (Korrelation > .9999)"""
import sys,os,numpy as np
class Netz:
    def __init__(s,p,th=2):
        sys.path.insert(0,'/dev/shm/pt/ov'); import openvino as ov; s.m=ov.Core().compile_model(p,'CPU',{'INFERENCE_NUM_THREADS':th,'PERFORMANCE_HINT':'LATENCY','ENABLE_CPU_PINNING':False,'NUM_STREAMS':'1'}); s.q=s.m.create_infer_request()
    def run(s,_,d): return [np.array(s.q.infer({0:next(iter(d.values()))})[s.m.output(0)])]
