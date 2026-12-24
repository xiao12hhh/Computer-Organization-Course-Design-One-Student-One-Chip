"""Compare a byte store in Logisim with the RV32 model and NPC device handler.

Requires Python 3, Pillow, Logisim-evolution and GCC/G++. No ROM needed.
The serial case reuses the project device handler. It does not simulate RTL.
"""
import argparse
from pathlib import Path
import subprocess
import re
import json
from PIL import Image
import generate_processors as g
from generate_minirv import build
from minirv_model import CPU, i, s

root = Path(__file__).resolve().parents[1]
out = root / "build" / "char-path"
evidence = root / "docs" / "evidence"


def frame():
    # The archived 800 x 600 window has a 512 x 480 viewport at (144, 60).
    rgb = Image.open(evidence / "week16-nemu.png").convert("RGB")
    saved = (evidence / "week16-npc-frame.txt").read_text(encoding="ascii").splitlines()
    assert rgb.size == (800, 600) and len(saved) == 31 and saved[30].startswith("NES_FRAME 40 ")
    assert [len(row) for row in saved[:30]] == [64]*28 + [63, 64]
    lines = []
    for y in range(30):
        line = ""
        for x in range(64):
            r, green, b = rgb.getpixel((144 + 8*x, 60 + 16*y))
            lum = (3*r + 6*green + b)//10
            char = " .:-=+*#%@"[lum*9//255]
            line += char
            if (x, y) == (10, 5):
                example = dict(rgb=[r, green, b], brightness=lum, index=lum*9//255,
                               character=char, ascii=hex(ord(char)))
        lines.append(line)
    assert example["character"] == "#"
    assert all(pred.startswith(log) for pred, log in zip(lines, saved[:30]))
    # Row 29 in the archived text ends at column 63. Never count an unsaved cell.
    return {"sample_row6_col11": example, "matching_rows_rstrip": sum(
            pred.rstrip() == log.rstrip() for pred, log in zip(lines, saved[:30])),
            "matching_saved_characters": sum(map(len, saved[:30])),
            "unrecorded_row29_col64_predicted": lines[28][63]}


def ram_test(exe):
    # Write '#' (0x23) and immediately read it back using LBU.
    words = [0x000010b7, i(0x13, 2, 0, 35), s(1, 2, 0, 0), i(3, 3, 1, 0, 4), i(0x67, 0, 0, 16)]
    g.OUT = out
    build("byte_check", words, 4)
    res = subprocess.run([exe, "-o", "en", "-t", "table", str(out / "byte_check.circ")],
                         check=True, timeout=90, capture_output=True)
    (out / "logisim.log").write_bytes(res.stdout)
    rows = []
    for line in res.stdout.decode(errors="replace").splitlines():
        fields = line.split("\t")
        if len(fields) == 19 and all(re.fullmatch("[01 ]+", v) for v in fields):
            rows.append([int(v.replace(" ", ""), 2) for v in fields])
    assert len(rows) == 5
    cpu = CPU(words)
    for k, row in enumerate(rows):
        assert row == [cpu.pc, *cpu.r, 0, k]
        if k < 4:
            cpu.step()
    assert rows[-1][4] == ord("#")
    return [dict(pc=hex(row[0]), x1=hex(row[2]), x2=hex(row[3]), x3=hex(row[4])) for row in rows]


def serial_test():
    # Compile the original NPC byte-write callback separately from the RTL.
    cpp = (root / "npc/minirv/main.cpp").read_text(encoding="utf8")
    assert "serial=0x10000000" in cpp
    handler = cpp[cpp.index('extern "C" void pmem_write'):cpp.index('extern "C" void npc_trap')]
    main = r'''
#include <cstdio>
#include <cstdint>
#include <stdexcept>
#include <vector>
extern "C" {
#include "rv32.h"
}
const uint32_t serial=0x10000000;
bool diff=false, quiet=false;
unsigned serial_bytes=0, stores=0;
struct Store {uint32_t addr,data;int size;};
std::vector<Store> actual;
std::vector<uint8_t> memory;
void ram_write(std::vector<uint8_t>&,uint32_t,int,uint32_t){ throw std::runtime_error("unexpected RAM write"); }
''' + handler + r'''
void io(uint32_t addr,int size,uint32_t v){
  if(addr!=serial || size!=1 || v!=35) throw std::runtime_error("bad store");
  pmem_write(addr,v,1);
}
int main(){
  uint32_t pc=0x80000000,regs[32]={};
  for(uint32_t ins : {0x100000b7u,0x02300113u,0x00208023u}){
    uint32_t next;
    if(rv32_execute(ins,pc,regs,&next,nullptr,io)!=RV_OK || next!=pc+4) return 1;
    pc=next;
  }
  return stores!=1 || serial_bytes!=1 || regs[1]!=serial || regs[2]!=35;
}
'''
    (out / "serial.cpp").write_text(main, encoding="utf8")
    subprocess.run(["g++","-x","c","-std=c11","-c",str(root/"pa2/rv32.c"),"-o","rv32.o"], cwd=out, check=True)
    subprocess.run(["g++","-static","-std=c++14","-I",str(root/"pa2"),"serial.cpp","rv32.o","-o","check.exe"], cwd=out, check=True)
    char = subprocess.check_output([str(out/"check.exe")], cwd=out)
    assert char == b"#"
    return {"address":"0x10000000","size":1,"output":char.decode("ascii")}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--exe",default=r"D:\Logisim\logisim-evolution.exe")
    args = p.parse_args()
    out.mkdir(exist_ok=True,parents=True)
    result = dict(frame=frame(), logisim=ram_test(args.exe), c_model_and_npc_callback=serial_test())
    print(json.dumps(result))
    (out/"checks.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
