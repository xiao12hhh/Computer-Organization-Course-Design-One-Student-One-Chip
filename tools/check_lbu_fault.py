"""Reproduce the minirv LBU fault-injection exercise on two generated Logisim copies."""
import argparse
import csv
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

import generate_processors as g
from generate_minirv import build
from minirv_model import CPU, i

BASE = 0x500
CASES = [*range(256), 0x37]
OUT = Path(__file__).resolve().parents[1] / "build" / "lbu-check"


def make_circuits():
    # RAM words are little-endian. ROM contains 257 loads and a safe final jump.
    program = [i(3, 10, 0, BASE + b, 4) for b in CASES]
    program.append(i(0x67, 0, 0, len(CASES) * 4))
    ram = bytes(range(256))
    init = OUT / "bytes.hex"
    with init.open("w", encoding="ascii") as f:
        print("v3.0 hex words addressed", file=f)
        for offset in range(0, len(ram), 32):
            values = [int.from_bytes(ram[j:j+4], "little") for j in range(offset, offset+32, 4)]
            print(f"{(BASE + offset)//4:05x}:", *(f"{v:08x}" for v in values), file=f)
    g.OUT = OUT
    build("lbu_check", program, len(CASES))
    circuit = OUT / "lbu_check.circ"
    altered = OUT / "sign_copy.circ"
    tree = ET.parse(circuit)
    targets = []
    for comp in tree.iter("comp"):
        if comp.get("name") != "Bit Extender":
            continue
        attrs = {a.get("name"): a for a in comp.findall("a")}
        if (attrs["in_width"].get("val"), attrs["out_width"].get("val")) == ("8", "32"):
            targets.append(attrs["type"])
    if len(targets) != 1 or targets[0].get("val") != "zero":
        raise ValueError("Expected one zero-extending byte load path")
    targets[0].set("val", "sign")
    tree.write(altered, encoding="utf-8", xml_declaration=True)
    cpu = CPU(program)
    cpu.mem[BASE:BASE+len(ram)] = ram
    return circuit, altered, init, cpu


def run(exe, circuit, init):
    result = subprocess.run([exe, "-o", "en", "-t", "table", "-l", str(init), str(circuit)],
                            capture_output=True, check=True, timeout=180)
    (OUT / (circuit.stem + ".log")).write_bytes(result.stdout)
    rows = []
    for line in result.stdout.decode(errors="replace").splitlines():
        parts = line.split("\t")
        if len(parts) == 19 and all(re.fullmatch("[01 ]+", x) for x in parts):
            rows.append([int(x.replace(" ", ""), 2) for x in parts])
    if len(rows) != len(CASES)+1:
        raise RuntimeError(f"Unexpected trace size: {len(rows)}")
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--exe", default=r"D:\Logisim\logisim-evolution.exe")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    normal, changed, init, model = make_circuits()
    a, b = (run(args.exe, c, init) for c in (normal, changed))
    if not a[0] == b[0] == [0]*19:
        raise AssertionError("Unexpected reset state")
    failures = []
    with (OUT / "trace.csv").open("w", newline="", encoding="utf-8") as f:
        write = csv.writer(f).writerow
        write(["step", "pc_before", "address", "byte", "model_a0", "normal_a0", "sign_a0", "mismatch"])
        for step, value in enumerate(CASES, start=1):
            pc = model.pc
            model.step()
            expected = [model.pc, *model.r, 0, step]
            test = expected.copy()
            if value >= 128:
                test[11] |= 0xffffff00
            if model.r[10] != value or a[step] != expected or b[step] != test:
                raise AssertionError((step, expected, a[step], b[step]))
            mismatch = int(b[step] != expected)
            if mismatch:
                failures.append(step)
            write([step, f"0x{pc:03X}", f"0x{BASE+value:03X}", f"0x{value:02X}",
                   *(f"0x{n:08X}" for n in (model.r[10], a[step][11], b[step][11])), mismatch])
    if failures != list(range(129, 257)) or a[-1] != b[-1] or a[-1][11] != 55:
        raise AssertionError("Unexpected fault coverage or final state")
    summary = dict(unique_inputs=256, load_count=len(CASES), normal_mismatches=0,
                   injected_mismatches=len(failures), first_step=failures[0],
                   first_pc=4*(failures[0]-1), final_a0=a[-1][11], injected_final_a0=b[-1][11])
    print(json.dumps(summary))
    (OUT / "result.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
