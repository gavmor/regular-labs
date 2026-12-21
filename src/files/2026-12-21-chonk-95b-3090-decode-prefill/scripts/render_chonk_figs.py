import asyncio, base64, json, sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

src = Path(sys.argv[1])
dest = Path(sys.argv[2])
analysis = json.loads(src.read_text())
LABELS = {
    "P1-diverse-4k": "diverse 4K",
    "P3-diverse-14k": "diverse 14K",
    "P2-repeated-14k": "repeated 14K",
    "P3L-diverse-31k": "diverse 31K",
    "P2L-repeated-31k": "repeated 31K",
}
ORDER = list(LABELS)
cells = {}
for c in analysis["cells"]:
    key = (c["prompt"], c["arm"])
    # 14K-and-under prompts come from the 16K-context loads (6 runs); 31K prompts only exist at 32K (3 runs)
    if c["prompt"] in ("P3L-diverse-31k", "P2L-repeated-31k") or c["ctx"] == 16384:
        cells[key] = c
ARM = {"chonk": "chonk.cpp", "stock": "llama.cpp (same flags)"}


def rows(metric):
    out = []
    for p in ORDER:
        for arm in ("stock", "chonk"):
            out.append({"prompt": LABELS[p], "engine": ARM[arm], "tok_s": round(cells[(p, arm)][metric], 1)})
    return out


async def render(s, metric, title, subtitle, name):
    spec = {
        "data": {"values": rows(metric)},
        "chart_spec": {
            "chartType": "Grouped Bar Chart", "title": title, "subtitle": subtitle,
            "encodings": {"x": {"field": "prompt"}, "y": {"field": "tok_s"},
                          "group": {"field": "engine"}, "color": {"field": "engine"}},
        },
        "backend": "vegalite",
    }
    res = await s.call_tool("render_chart", {**spec, "format": "png", "scale": 2})
    for c in res.content:
        if getattr(c, "type", None) == "image":
            out = dest / name
            out.write_bytes(base64.b64decode(c.data))
            print("wrote", out, out.stat().st_size)
            return
        if getattr(c, "type", None) == "text":
            print(c.text[:600])
    print("is_error", res.is_error)


async def main():
    dest.mkdir(parents=True, exist_ok=True)
    async with stdio_client(StdioServerParameters(command="npx", args=["-y", "flint-chart-mcp"])) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            await render(s, "decode_median", "chonk.cpp decodes 1.6-2.0x faster than same-flag llama.cpp",
                         "Median decode tok/s, NemoChonk-95B on one RTX 3090, MTP-2, 128 output tokens", "decode.png")
            await render(s, "prefill_median", "Prefill gain is about 10%",
                         "Median prefill tok/s, same model and prompts, prompt cache off", "prefill.png")

asyncio.run(main())
