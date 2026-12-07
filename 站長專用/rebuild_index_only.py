import sys
sys.path.insert(0, r"C:\Users\User\ahpal-library\src")
sys.path.insert(0, r"C:\Users\User\ahpal-library")
import build_library as B
data = B.load_topics()
# 只重建 PowerShell 系列索引 + 根目錄索引，不生成任何課程、不呼叫 API
B.update_series_index("powershell", data["series"]["powershell"])
B.update_root_index(data)
print("索引重建完成")