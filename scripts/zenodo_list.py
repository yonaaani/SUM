import json, sys
d = json.load(open("/tmp/zenodo.json"))
print("Title:", d.get("title"))
for f in d.get("files", []):
    key = f["key"]
    size_mb = f["size"] / 1024 / 1024
    url = f["links"]["self"]
    print(f"  {key:55s} {size_mb:8.1f} MB  {url}")
