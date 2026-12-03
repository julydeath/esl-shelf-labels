/* CH32V003 reset entry: no interrupts are used, so there is no vector table. Execution starts at 0x00000000. */
    .section .init, "ax"
    .globl _start
_start:
    .option push
    .option norelax
    la   gp, __global_pointer$
    .option pop
    la   sp, _eusrstack
    la   a0, _sidata          /* copy .data from flash to RAM */
    la   a1, _sdata
    la   a2, _edata
1:  bgeu a1, a2, 2f
    lw   t0, 0(a0)
    sw   t0, 0(a1)
    addi a0, a0, 4
    addi a1, a1, 4
    j    1b
2:  la   a1, _sbss            /* zero .bss */
    la   a2, _ebss
3:  bgeu a1, a2, 4f
    sw   zero, 0(a1)
    addi a1, a1, 4
    j    3b
4:  call main
5:  j    5b
