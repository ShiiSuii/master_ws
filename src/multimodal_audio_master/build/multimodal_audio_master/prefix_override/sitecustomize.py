import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/pablo/master_ws/src/multimodal_audio_master/install/multimodal_audio_master'
