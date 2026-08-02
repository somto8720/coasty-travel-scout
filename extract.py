import re
path = r"C:\Users\DELL\Desktop\coasty_trader\flight_recorder.html"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()
res = re.findall(r'<div class="reasoning">"(.*?)"</div>', text)
for i, r in enumerate(res):
    print(f"Step {i+1}: {r}")
