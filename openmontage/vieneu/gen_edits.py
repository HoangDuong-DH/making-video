import os
from vieneu import Vieneu
v = Vieneu()
out = r"D:\KOC-Video-Studio\openmontage\remotion-composer\public"
lines = {
    "vo_hyg": "Bò lên cả thức ăn, gây mất vệ sinh cho cả nhà.",
    "vo_n6": "Công thức thiên nhiên dịu nhẹ, vẫn khử sạch mùi tanh và mùi dầu mỡ nhờ thành phần cồn thực phẩm an toàn.",
    "vo_n7": "An toàn để xịt quanh bé yêu và cả thú cưng trong nhà.",
}
for n, t in lines.items():
    v.save(v.infer(t), os.path.join(out, n + ".wav"))
    print("OK", n, flush=True)
print("DONE", flush=True)
