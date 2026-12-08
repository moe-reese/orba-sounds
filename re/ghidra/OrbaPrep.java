// Pre-analysis: add the second firmware region and seed Thumb functions from pointers found in the image.
// Args: <path to fw_20010000.bin>
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.mem.*;
import ghidra.program.model.lang.*;
import ghidra.app.cmd.disassemble.ArmDisassembleCommand;
import ghidra.app.cmd.function.CreateFunctionCmd;
import java.io.*;
import java.math.BigInteger;
import java.nio.file.*;

public class OrbaPrep extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        Memory mem = currentProgram.getMemory();
        byte[] data = Files.readAllBytes(Paths.get(args[0]));
        Address ramBase = toAddr(0x20010000L);
        MemoryBlock b = mem.createInitializedBlock("code2", ramBase, new ByteArrayInputStream(data), data.length, monitor, false);
        // read-only so the decompiler treats literal pools as constants and resolves call targets
        b.setRead(true); b.setWrite(false); b.setExecute(true);
        MemoryBlock flash = mem.getBlock(toAddr(0x08000000L));
        flash.setExecute(true);
        flash.setWrite(false);
        // RAM regions referenced by code (uninitialized)
        mem.createUninitializedBlock("ram_lo", toAddr(0x20000000L), 0x10000, false).setWrite(true);
        mem.createUninitializedBlock("ram_hi", toAddr(0x2002e4f8L), 0x80000 - 0x2e4f8 + 0x10000, false).setWrite(true);
        mem.createUninitializedBlock("periph", toAddr(0x40000000L), 0x20000000L, false).setVolatile(true);

        Register tmode = currentProgram.getRegister("TMode");
        int seeded = 0;
        // Reset vector
        // flash code ends where read-only strings begin (~0x0800c800)
        long[] regions = {0x08000000L, 0x0800c800L, 0x20010000L, 0x20010000L + data.length};
        for (MemoryBlock blk : new MemoryBlock[]{flash, b}) {
            Address a = blk.getStart();
            Address end = blk.getEnd().subtract(3);
            while (a.compareTo(end) <= 0) {
                long v = mem.getInt(a) & 0xffffffffL;
                if ((v & 1) == 1) {
                    long t = v - 1;
                    boolean inCode = (t >= regions[0] && t < regions[1]) || (t >= regions[2] && t < regions[3]);
                    if (inCode && (t & 1) == 0) {
                        Address ta = toAddr(t);
                        int hw = mem.getShort(ta) & 0xffff;
                        // any Thumb pointer into code; skip erased flash / zero padding
                        if (hw != 0xffff && hw != 0x0000) {
                            if (getFunctionAt(ta) == null && getInstructionContaining(ta) == null) {
                                try {
                                    currentProgram.getProgramContext().setValue(tmode, ta, ta, BigInteger.ONE);
                                } catch (Exception e) {
                                    a = a.add(4);
                                    continue;
                                }
                                new ArmDisassembleCommand(ta, null, true).applyTo(currentProgram, monitor);
                                new CreateFunctionCmd(ta).applyTo(currentProgram, monitor);
                                seeded++;
                            }
                        }
                    }
                }
                a = a.add(4);
            }
        }
        println("Seeded functions: " + seeded);
    }
}
