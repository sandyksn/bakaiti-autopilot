import gdown, sys, json
IDS = """1H2zyHYekjCGYvxlGdVXGKQFgWWVcLBTa
1xQbk4-slN9tfsUxbpliWO6n851ylGeiq
16Xaqtybb4j7GNu4pHpH7NNjeQwdosZbf
18Ej74EDdg8pp5B5bfoI0hksfOZwRiknR
1fZCC_bUJ8QPvvyCrQHDeValLM-bgsXkp
1LZNP23hRCOMdwtMKMJxs1wWylase0c0b
1-5aGn5y92WtIRLfV2RQkMiFesbcXtQT1
11nMYXMcXrn2C6xIwcYxBEcyeaiWxL6am
17jq5QkhU_pNFsWewHB36n_kMVKLxuDwT
19Lw5zbUcN_OEOqsW5HU1BpXoS4s-Vx4v
1L-iJ6W_Z6w7O1EGQFlJlbbkPS6Vsn7L5""".split()
for i in IDS:
    try:
        files = gdown.download_folder(id=i, skip_download=True, quiet=True, remaining_ok=True)
        files = files or []
        print("FOLDER", i, "files:", len(files))
        for f in files[:5]: print("   ", f.path)
    except Exception as e:
        print("FOLDER", i, "ERROR", str(e)[:200])
